"""`engine watch`: a paid model watches the finished video and thumbnail like the external critic.

Uploads a 720p copy of `final/video_16x9.mp4` and the thumbnail to the Gemini Files API, asks
the producer's critic rubric (filled in from the channel's `viewer_review` block), adds the
post-render QA findings as already-known, and writes `07_viewer_review.md`. The upload is deleted
afterwards (Google also drops it after 48 h). It reports, never blocks.
"""

from __future__ import annotations

import re
import subprocess
import tempfile
import time
from datetime import datetime
from pathlib import Path

from engine.config import EngineSettings
from engine.models import ChannelProfile, Storyboard

REPORT_NAME = "07_viewer_review.md"

RUBRIC = """Role: Evaluate this 16:9 YouTube video and thumbnail objectively from two perspectives: a skeptical {niche} viewer and a YouTube Partner Program (YPP) monetization reviewer.

Rules:
- Zero sycophancy, politeness, or filler.
- Do not invent flaws to sound critical. If an element meets the bar, mark it PASS and move on.
- Anchor visual and editorial standards to top independent {niche} channels{refs}—not legacy newsrooms with 15-person motion teams.

Evaluate these four dimensions:
1. Click & Hook (Thumbnail + 0:00–0:15): Does the thumbnail earn a click without clickbait, and does the first 15 seconds justify watching further?
2. Writing, Voice & Pacing: Does the delivery feel sharp, human, and well-paced, or does it read as AI-generated, repetitive, or desynced?
3. Visual Execution: Do the graphics, typography, and motion clarify the {niche} argument, or do they look templated, cluttered, or broken?
4. YPP Monetization Risk: Does this demonstrate clear original editorial value, or does it risk a "repetitious/automated content" flag?

Output Format (Strict):
1. VERDICT: [SHIP / REVISE / SCRAP]
2. SCORECARD: For each of the 4 dimensions, output PASS or FAIL with a 1-sentence justification.
3. EXECUTION QUEUE (Only if REVISE or SCRAP):
List only concrete, actionable fixes ordered by impact (blockers first). Use this exact format:
- [Timestamp or "Thumbnail"] | [Problem] -> [Exact fix to implement]
- Do not include vague advice (e.g., "make it more engaging"). Specify what to cut, rewrite, re-time, or redesign."""


def build_prompt(channel: ChannelProfile, title: str, known_issues: list[str]) -> str:
    vr = channel.viewer_review
    refs = f" (e.g., {', '.join(vr.reference_channels)})" if vr.reference_channels else ""
    prompt = RUBRIC.format(niche=vr.niche, refs=refs)
    prompt += f"\n\nVideo title: {title}\nThe first attachment is the video, the second the thumbnail."
    if known_issues:
        prompt += ("\n\nAlready flagged by automated checks (the producer knows; list one only if it is worse "
                   "than described or you would order it differently):\n" + "\n".join(f"- {k}" for k in known_issues))
    return prompt


def known_issues(ep_dir: Path) -> list[str]:
    """FAIL/WARN rows from 06_qa_report.md, compacted to one line each."""
    report = ep_dir / "06_qa_report.md"
    if not report.exists():
        return []
    rows = []
    for line in report.read_text(encoding="utf-8").splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        # | Time | Beat | Check | Severity | Finding |
        if len(cells) >= 5 and cells[3].lower() in {"fail", "warn"}:
            rows.append(f"{cells[0]} {cells[1]} ({cells[3]}): {cells[4]}")
    return rows[:40]


def parse_verdict(text: str) -> str:
    m = re.search(r"VERDICT\W*\[?\s*(SHIP|REVISE|SCRAP)", text, re.I)
    return m.group(1).upper() if m else "UNKNOWN"


def _proxy(video: Path, out: Path) -> Path:
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(video), "-vf", "scale=-2:720", "-c:v", "libx264",
                    "-preset", "veryfast", "-crf", "30", "-c:a", "aac", "-b:a", "96k", str(out)], check=True)
    return out


def _wait_active(client, f, timeout_s: int = 600):
    start = time.time()
    while getattr(f.state, "name", str(f.state)) == "PROCESSING":
        if time.time() - start > timeout_s:
            raise TimeoutError("Gemini is still processing the upload")
        time.sleep(5)
        f = client.files.get(name=f.name)
    if getattr(f.state, "name", str(f.state)) != "ACTIVE":
        raise RuntimeError(f"Upload failed: {f.state}")
    return f


def run_viewer_review(settings: EngineSettings, ep_dir: Path, log=None) -> tuple[str, Path]:
    """Upload, review, write 07_viewer_review.md; returns (verdict, report path). Paid call."""
    from google import genai
    from google.genai import types

    video = ep_dir / "final" / "video_16x9.mp4"
    if not video.exists():
        raise FileNotFoundError(f"No render at {video}; run the render stage first.")
    thumb = next((p for p in (ep_dir / "assets" / "thumbnail.png", ep_dir / "previews" / "thumbnail.png") if p.exists()), None)
    if thumb is None:
        raise FileNotFoundError("No thumbnail (assets/thumbnail.png or previews/thumbnail.png).")
    if not settings.gemini_api_key:
        raise RuntimeError("engine watch needs GEMINI_API_KEY in .env.")
    sb = Storyboard.model_validate_json((ep_dir / "04_storyboard.json").read_text(encoding="utf-8"))
    model = settings.watch_model or settings.llm_writer_model
    issues = known_issues(ep_dir)
    prompt = build_prompt(sb.channel_profile, sb.title, issues)

    client = genai.Client(api_key=settings.gemini_api_key)
    uploaded = None
    with tempfile.TemporaryDirectory() as tmp:
        if log:
            log("making a 720p copy")
        proxy = _proxy(video, Path(tmp) / "review_720p.mp4")
        try:
            if log:
                log("uploading to Gemini")
            uploaded = _wait_active(client, client.files.upload(file=str(proxy), config={"mime_type": "video/mp4"}))
            if log:
                log(f"{model} is watching")
            config = types.GenerateContentConfig(
                thinking_config=types.ThinkingConfig(thinking_level="high") if "gemini-4" in model else None)
            resp = client.models.generate_content(
                model=model,
                contents=[uploaded, types.Part.from_bytes(data=thumb.read_bytes(), mime_type="image/png"), prompt],
                config=config,
            )
            text = (resp.text or "").strip()
            um = getattr(resp, "usage_metadata", None)
        finally:
            if uploaded is not None:
                try:
                    client.files.delete(name=uploaded.name)
                except Exception:  # noqa: BLE001 - Google deletes it after 48 h anyway
                    pass

    verdict = parse_verdict(text)
    usage = (f"{getattr(um, 'prompt_token_count', '?')} in / {getattr(um, 'candidates_token_count', '?')} out"
             f" / {getattr(um, 'thoughts_token_count', 0) or 0} thinking tokens") if um else "unknown"
    out = ep_dir / REPORT_NAME
    out.write_text(
        f"# Viewer review: {verdict}\n\n"
        f"Model `{model}`, {datetime.now():%Y-%m-%d %H:%M}, thumbnail `{thumb.relative_to(ep_dir)}`, "
        f"{len(issues)} known QA issues passed in. Tokens: {usage}.\n\n{text}\n",
        encoding="utf-8",
    )
    return verdict, out
