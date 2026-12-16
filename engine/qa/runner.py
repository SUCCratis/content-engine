"""Run post-render QA on an episode: frames -> mechanical checks -> optional AI review -> 06_qa_report.md."""

from __future__ import annotations

from pathlib import Path

from engine.config import EngineSettings
from engine.models import Storyboard
from engine.qa.frame_review import review_frames
from engine.qa.post_render import QAReport, extract_beat_frames, run_mechanical_checks, write_report

REPORT_NAME = "06_qa_report.md"


def run_post_render_qa(
    settings: EngineSettings,
    ep_dir: Path,
    reviewer: str | None = None,
    log=None,
) -> tuple[QAReport, Path]:
    """Use the staged timing and layouts for the finished render, including picture holds."""
    ep_dir = Path(ep_dir)
    video = ep_dir / "final" / "video_16x9.mp4"
    if not video.exists():
        raise FileNotFoundError(f"No render at {video}. Run the render stage first.")
    props = video.with_suffix(".props.json")
    if not props.exists():
        props = ep_dir / "main_props.json"
    if not props.exists() or props.stat().st_mtime_ns > video.stat().st_mtime_ns:
        # A newer preview may already contain edits that are absent from this MP4.
        props = ep_dir / "04_storyboard.json"
    sb = Storyboard.model_validate_json(props.read_bytes())
    frames = extract_beat_frames(video, sb, ep_dir / "final" / "qa_frames")
    report = QAReport(frames=frames)
    report.findings = run_mechanical_checks(sb, frames, ep_dir / "assets")
    ai, label = review_frames(settings, sb, frames, reviewer if reviewer is not None else settings.qa_review, log=log)
    if ai:
        order = {b.id: i for i, b in enumerate(sb.beats)}
        report.findings = sorted(report.findings + ai, key=lambda f: (order.get(f.beat_id, 10**6), f.check))
    report.reviewed_by = label
    path = write_report(report, sb, ep_dir / REPORT_NAME)
    return report, path
