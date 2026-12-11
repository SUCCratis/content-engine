"""Optional AI frame review: does each clipping/hero frame show what the narration says?

Reviewer spec (`QA_REVIEW` in .env or `engine qa --review`):
- `off`                      no AI review (default)
- `ollama:<model>`           a local Ollama vision model, e.g. `ollama:qwen3.8:27b` (free, private)
- `gemini` / `gemini:<model>` Gemini (paid; defaults to LLM_FAST_MODEL)

Data beats (charts, stat cards) are skipped: their pictures come from bound dossier data.
"""

from __future__ import annotations

import base64
from pathlib import Path

import httpx
from pydantic import BaseModel

from engine.config import EngineSettings
from engine.models import Storyboard, VisualComponentType
from engine.qa.post_render import Finding, _beat_time

REVIEWED_COMPONENTS = {
    VisualComponentType.EDITORIAL_CLIPPING,
    VisualComponentType.EDITORIAL_ARTIFACT,
    VisualComponentType.MEDIA_OR_3D_HERO,
    VisualComponentType.CUSTOM_SCENE,
}

PROMPT = """You check one frame of an editorial explainer video against the sentence spoken over it.
Spoken narration: "{narration}"
Ignore the large serif headline at the top and the small source footer: they were written to match
the narration. Judge ONLY the evidence in the middle of the frame: the pasted clipping, document,
photo or illustration, and above all any highlighted line in it.
1. on_screen_text: transcribe the evidence's main text briefly ("" for a picture without text).
2. match: does the evidence support what is being SAID? "match" = same specific claim or subject;
   "partial" = same broad topic but a different specific point; "mismatch" = different subject.
   Illustrations only need to depict the spoken subject.
3. contradicts_narration: true only if the evidence states the opposite of the narration
   (e.g. narration says losses, clipping says improvement).
4. text_cut_off: true if words or lines of the evidence are visibly cropped mid-word at an edge
   (a torn paper edge alone does not count).
5. reason: one short sentence naming the specific difference, if any."""


class FrameVerdict(BaseModel):
    on_screen_text: str = ""
    match: str = "match"  # match | partial | mismatch
    contradicts_narration: bool = False
    text_cut_off: bool = False
    reason: str = ""


class ReviewConfigError(RuntimeError):
    pass


def parse_reviewer(spec: str) -> tuple[str, str]:
    """'ollama:qwen3.8:27b' -> ('ollama', 'qwen3.8:27b'); 'gemini' -> ('gemini', ''); 'off' -> ('off', '')."""
    spec = (spec or "off").strip()
    kind, _, model = spec.partition(":")
    kind = kind.lower()
    if kind in ("", "off", "none"):
        return "off", ""
    if kind == "ollama":
        if not model:
            raise ReviewConfigError("QA review 'ollama' needs a model, e.g. ollama:qwen3.8:27b")
        return "ollama", model
    if kind == "gemini":
        return "gemini", model
    raise ReviewConfigError(f"Unknown QA reviewer {spec!r}. Use off | ollama:<model> | gemini[:<model>].")


def _ask_ollama(host: str, model: str, prompt: str, image: Path) -> FrameVerdict:
    resp = httpx.post(
        f"{host.rstrip('/')}/api/chat",
        timeout=900,
        json={
            "model": model,
            "stream": False,
            "think": False,
            "format": FrameVerdict.model_json_schema(),
            "options": {"temperature": 0},
            "messages": [{"role": "user", "content": prompt,
                          "images": [base64.b64encode(image.read_bytes()).decode()]}],
        },
    )
    resp.raise_for_status()
    return FrameVerdict.model_validate_json(resp.json()["message"]["content"])


def _ask_gemini(client, model: str, prompt: str, image: Path) -> FrameVerdict:
    from google.genai import types

    from engine.llm.gemini_provider import build_gemini_config

    resp = client.models.generate_content(
        model=model,
        contents=[types.Part.from_bytes(data=image.read_bytes(), mime_type="image/jpeg"), prompt],
        config=build_gemini_config(model_name=model, response_schema=FrameVerdict),
    )
    return FrameVerdict.model_validate_json(resp.text)


def review_frames(
    settings: EngineSettings,
    sb: Storyboard,
    frames: dict[str, Path],
    reviewer: str,
    log=None,
) -> tuple[list[Finding], str]:
    """Review picture beats; returns findings and a label for the report ('' when off)."""
    kind, model = parse_reviewer(reviewer)
    if kind == "off":
        return [], ""
    if kind == "gemini":
        if not settings.gemini_api_key:
            raise ReviewConfigError("QA review 'gemini' needs GEMINI_API_KEY in .env.")
        from google import genai

        client = genai.Client(api_key=settings.gemini_api_key)
        model = model or settings.llm_fast_model
        ask = lambda prompt, img: _ask_gemini(client, model, prompt, img)  # noqa: E731
    else:
        ask = lambda prompt, img: _ask_ollama(settings.ollama_host, model, prompt, img)  # noqa: E731

    findings: list[Finding] = []
    for i, b in enumerate(sb.beats):
        if b.visual_component not in REVIEWED_COMPONENTS or b.id not in frames:
            continue
        v = ask(PROMPT.format(narration=b.narration), frames[b.id])
        if log:
            log(f"{b.id}: {v.match}{' contradicts' if v.contradicts_narration else ''}"
                f"{' cut-off' if v.text_cut_off else ''}")
        t = _beat_time(sb, i)
        if v.contradicts_narration:
            findings.append(Finding("frame_contradicts", "fail", f"frame says the opposite: {v.reason}", b.id, t))
        elif v.match == "mismatch":
            findings.append(Finding("frame_mismatch", "fail", f"frame doesn't show what is said: {v.reason}", b.id, t))
        elif v.match == "partial":
            findings.append(Finding("frame_partial", "warn", f"frame only loosely fits: {v.reason}", b.id, t))
        if v.text_cut_off:
            findings.append(Finding("frame_text_cut_off", "warn", f"text looks cropped: {v.reason}", b.id, t))
    return findings, f"{kind}:{model}"

