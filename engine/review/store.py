"""Timeline lookup, JSON persistence, and agent-ready Markdown export for video review notes."""

from __future__ import annotations

import json
import uuid
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any

CATEGORIES = ("visual", "audio", "script", "pacing", "data", "other")


def format_timestamp(seconds: float) -> str:
    """Format seconds as MM:SS.d (or H:MM:SS.d if >= 1 hour)."""
    s = max(0.0, float(seconds))
    total_tenths = int(round(s * 10))
    tenths = total_tenths % 10
    total_secs = total_tenths // 10
    hrs = total_secs // 3600
    mins = (total_secs % 3600) // 60
    secs = total_secs % 60
    if hrs > 0:
        return f"{hrs}:{mins:02d}:{secs:02d}.{tenths}"
    return f"{mins:02d}:{secs:02d}.{tenths}"


@dataclass
class BeatSpan:
    id: str
    start_s: float
    end_s: float
    chapter: str = ""
    shot_type: str = ""
    visual_component: str = ""
    headline: str = ""
    narration: str = ""
    asset_file: str = ""
    visual_mode: str = ""
    visual_source_id: str = ""  # if visual_mode == "hold", the beat whose visual is on screen

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "start_s": round(self.start_s, 3),
            "end_s": round(self.end_s, 3),
            "chapter": self.chapter,
            "shot_type": self.shot_type,
            "visual_component": self.visual_component,
            "headline": self.headline,
            "narration": self.narration,
            "asset_file": self.asset_file,
            "visual_mode": self.visual_mode,
            "visual_source_id": self.visual_source_id,
        }


@dataclass
class TimelineContext:
    fps: float = 30.0
    total_seconds: float = 0.0
    title: str = ""
    beats: list[BeatSpan] = field(default_factory=list)
    intro_span: tuple[float, float] | None = None
    outro_span: tuple[float, float] | None = None

    def lookup(self, seconds: float) -> dict[str, Any]:
        """Return structured beat/bookend context for a playback timestamp."""
        t = max(0.0, float(seconds))
        if self.intro_span and self.intro_span[0] <= t < self.intro_span[1]:
            return {
                "kind": "intro",
                "beat_id": "intro_sting",
                "label": "Intro sting",
                "visual_component": "IntroSting",
                "headline": "",
                "asset_file": "",
                "narration": "",
                "span": f"{format_timestamp(self.intro_span[0])}–{format_timestamp(self.intro_span[1])}",
            }
        if self.outro_span and t >= self.outro_span[0]:
            return {
                "kind": "outro",
                "beat_id": "end_card",
                "label": "End card",
                "visual_component": "EndCard",
                "headline": "",
                "asset_file": "",
                "narration": "",
                "span": f"{format_timestamp(self.outro_span[0])}–{format_timestamp(self.outro_span[1])}",
            }
        for b in self.beats:
            if b.start_s <= t < b.end_s:
                return {
                    "kind": "beat",
                    "beat_id": b.id,
                    "label": b.id,
                    "chapter": b.chapter,
                    "shot_type": b.shot_type,
                    "visual_component": b.visual_component,
                    "headline": b.headline,
                    "asset_file": b.asset_file,
                    "narration": b.narration,
                    "visual_mode": b.visual_mode,
                    "visual_source_id": b.visual_source_id,
                    "span": f"{format_timestamp(b.start_s)}–{format_timestamp(b.end_s)}",
                }
        # If timestamp is at or slightly past the last beat (e.g. final frame), match last beat
        if self.beats and t >= self.beats[-1].start_s:
            b = self.beats[-1]
            return {
                "kind": "beat",
                "beat_id": b.id,
                "label": b.id,
                "chapter": b.chapter,
                "shot_type": b.shot_type,
                "visual_component": b.visual_component,
                "headline": b.headline,
                "asset_file": b.asset_file,
                "narration": b.narration,
                "visual_mode": b.visual_mode,
                "visual_source_id": b.visual_source_id,
                "span": f"{format_timestamp(b.start_s)}–{format_timestamp(b.end_s)}",
            }
        return {
            "kind": "unknown",
            "beat_id": "",
            "label": "",
            "visual_component": "",
            "headline": "",
            "asset_file": "",
            "narration": "",
            "span": "",
        }

    def to_dict(self) -> dict[str, Any]:
        return {
            "fps": self.fps,
            "total_seconds": round(self.total_seconds, 3),
            "title": self.title,
            "intro_span": list(self.intro_span) if self.intro_span else None,
            "outro_span": list(self.outro_span) if self.outro_span else None,
            "beats": [b.to_dict() for b in self.beats],
        }


def load_timeline_context(episode_dir: Path | None) -> TimelineContext:
    """Load beat timing & metadata from main_props.json (or 04_storyboard.json fallback)."""
    if episode_dir is None:
        return TimelineContext()
    props_path = episode_dir / "main_props.json"
    sb_path = episode_dir / "04_storyboard.json"
    src = props_path if props_path.exists() else (sb_path if sb_path.exists() else None)
    if src is None:
        return TimelineContext()
    try:
        data = json.loads(src.read_text(encoding="utf-8"))
    except Exception:
        return TimelineContext()

    fps = float(data.get("fps") or 30.0)
    total_frames = int(data.get("total_frames") or 0)
    title = str(data.get("title") or "")

    intro_span = None
    intro_frames = int(data.get("intro_frames") or 0)
    if intro_frames > 0:
        intro_start = int(data.get("intro_start_frame") or 0)
        intro_span = (intro_start / fps, (intro_start + intro_frames) / fps)

    outro_span = None
    outro_frames = int(data.get("outro_frames") or 0)
    if outro_frames > 0:
        outro_start = int(data.get("outro_start_frame") or max(0, total_frames - outro_frames))
        outro_span = (outro_start / fps, (outro_start + outro_frames) / fps)

    beats: list[BeatSpan] = []
    last_visual_id = ""
    for raw in data.get("beats") or []:
        bid = str(raw.get("id") or "")
        start_f = int(raw.get("start_frame") or 0)
        dur_f = int(raw.get("duration_frames") or 0)
        payload = raw.get("data_payload") or {}
        asset_file = ""
        if isinstance(payload, dict):
            raw_asset = payload.get("asset_file") or payload.get("custom_component") or ""
            asset_file = Path(str(raw_asset)).name if raw_asset else ""
        visual_mode = str(raw.get("visual") or "").strip().lower()
        if visual_mode == "hold":
            visual_source_id = last_visual_id
        else:
            visual_source_id = bid
            last_visual_id = bid
        beats.append(
            BeatSpan(
                id=bid,
                start_s=start_f / fps,
                end_s=(start_f + dur_f) / fps,
                chapter=str(raw.get("chapter_label") or ""),
                shot_type=str(raw.get("shot_type") or ""),
                visual_component=str(raw.get("visual_component") or ""),
                headline=str(raw.get("headline") or ""),
                narration=str(raw.get("narration") or ""),
                asset_file=asset_file,
                visual_mode=visual_mode,
                visual_source_id=visual_source_id,
            )
        )

    return TimelineContext(
        fps=fps,
        total_seconds=(total_frames / fps) if total_frames else (beats[-1].end_s if beats else 0.0),
        title=title,
        beats=beats,
        intro_span=intro_span,
        outro_span=outro_span,
    )


def resolve_review_paths(
    target: Path, video_override: Path | None = None, out_override: Path | None = None
) -> tuple[Path | None, Path, Path, Path]:
    """Resolve (episode_dir, video_path, markdown_path, json_path) from an episode dir or video file."""
    target = Path(target)
    if target.is_file():
        video_path = video_override or target
        episode_dir = target.parent.parent if target.parent.name == "final" else None
        if out_override:
            md_path = Path(out_override)
        elif episode_dir and (episode_dir / "episode.json").exists():
            md_path = episode_dir / "08_producer_notes.md"
        else:
            md_path = target.with_name(f"{target.stem}_notes.md")
    else:
        episode_dir = target
        video_path = Path(video_override) if video_override else (episode_dir / "final" / "video_16x9.mp4")
        md_path = Path(out_override) if out_override else (episode_dir / "08_producer_notes.md")

    json_path = md_path.with_suffix(".json")
    return episode_dir, video_path, md_path, json_path


def normalize_categories(
    categories: list[str] | tuple[str, ...] | str | None = None,
    category: str | None = None,
) -> list[str]:
    """Normalize single or multiple category tags into a deduplicated non-empty list."""
    raw: list[str] = []
    if isinstance(categories, str):
        raw.extend(categories.split(","))
    elif categories:
        raw.extend(str(c) for c in categories)
    elif category:
        raw.extend(str(category).split(","))

    out: list[str] = []
    for item in raw:
        c = item.strip().lower()
        if not c:
            continue
        c = c if c in CATEGORIES else "other"
        if c not in out:
            out.append(c)
    return out or ["visual"]


def note_categories(note: dict[str, Any]) -> list[str]:
    """Read normalized categories from a note dict (supports legacy single `category`)."""
    return normalize_categories(note.get("categories"), note.get("category"))


class ReviewStore:
    """Manages timestamped review notes, auto-saving both JSON state and agent-ready Markdown."""

    def __init__(
        self,
        video_path: Path,
        md_path: Path,
        json_path: Path,
        timeline: TimelineContext | None = None,
        episode_name: str = "",
    ) -> None:
        self.video_path = Path(video_path)
        self.md_path = Path(md_path)
        self.json_path = Path(json_path)
        self.timeline = timeline or TimelineContext()
        self.episode_name = episode_name or self.video_path.stem
        self.notes: list[dict[str, Any]] = []
        self._load()

    def _load(self) -> None:
        if not self.json_path.exists():
            self.notes = []
            return
        try:
            raw = json.loads(self.json_path.read_text(encoding="utf-8"))
            if isinstance(raw, dict) and isinstance(raw.get("notes"), list):
                self.notes = raw["notes"]
            elif isinstance(raw, list):
                self.notes = raw
            self._sort()
        except Exception:
            self.notes = []

    def _sort(self) -> None:
        self.notes.sort(key=lambda n: (float(n.get("timestamp_s", 0.0)), str(n.get("created_at", ""))))

    def add(
        self,
        timestamp_s: float,
        text: str,
        category: str | None = None,
        categories: list[str] | None = None,
    ) -> dict[str, Any]:
        clean = text.strip()
        if not clean:
            raise ValueError("Note text cannot be empty")
        cats = normalize_categories(categories, category)
        ts = max(0.0, round(float(timestamp_s), 2))
        ctx = self.timeline.lookup(ts)
        note: dict[str, Any] = {
            "id": uuid.uuid4().hex[:8],
            "timestamp_s": ts,
            "timestamp": format_timestamp(ts),
            "category": cats[0],
            "categories": cats,
            "text": clean,
            "beat_id": ctx.get("beat_id", ""),
            "visual_component": ctx.get("visual_component", ""),
            "headline": ctx.get("headline", ""),
            "asset_file": ctx.get("asset_file", ""),
            "visual_mode": ctx.get("visual_mode", ""),
            "visual_source_id": ctx.get("visual_source_id", ""),
            "narration": ctx.get("narration", ""),
            "created_at": datetime.now().isoformat(timespec="seconds"),
        }
        self.notes.append(note)
        self._sort()
        self.save()
        return note

    def update(
        self,
        note_id: str,
        text: str | None = None,
        category: str | None = None,
        categories: list[str] | None = None,
        timestamp_s: float | None = None,
    ) -> dict[str, Any]:
        for note in self.notes:
            if note.get("id") == note_id:
                if text is not None:
                    clean = text.strip()
                    if not clean:
                        raise ValueError("Note text cannot be empty")
                    note["text"] = clean
                if categories is not None or category is not None:
                    cats = normalize_categories(categories, category)
                    note["categories"] = cats
                    note["category"] = cats[0]
                if timestamp_s is not None:
                    ts = max(0.0, round(float(timestamp_s), 2))
                    ctx = self.timeline.lookup(ts)
                    note["timestamp_s"] = ts
                    note["timestamp"] = format_timestamp(ts)
                    note["beat_id"] = ctx.get("beat_id", "")
                    note["visual_component"] = ctx.get("visual_component", "")
                    note["headline"] = ctx.get("headline", "")
                    note["asset_file"] = ctx.get("asset_file", "")
                    note["visual_mode"] = ctx.get("visual_mode", "")
                    note["visual_source_id"] = ctx.get("visual_source_id", "")
                    note["narration"] = ctx.get("narration", "")
                self._sort()
                self.save()
                return note
        raise KeyError(note_id)

    def delete(self, note_id: str) -> None:
        before = len(self.notes)
        self.notes = [n for n in self.notes if n.get("id") != note_id]
        if len(self.notes) == before:
            raise KeyError(note_id)
        self.save()

    def render_markdown(self) -> str:
        """Render an agent-ready Markdown checklist grouped chronologically with beat context."""
        now = datetime.now().strftime("%Y-%m-%d %H:%M")
        counts: dict[str, int] = {}
        for n in self.notes:
            for c in note_categories(n):
                counts[c] = counts.get(c, 0) + 1
        breakdown = ", ".join(f"{v} {k}" for k, v in sorted(counts.items())) if counts else "none yet"

        lines = [
            f"# Producer Review Notes — {self.episode_name}",
            "",
            f"- **Video:** `{self.video_path.as_posix()}`",
            f"- **Updated:** {now}",
            f"- **Notes:** {len(self.notes)} ({breakdown})",
            "",
            "## Notes (Chronological)",
            "",
        ]
        if not self.notes:
            lines.append("_No notes recorded yet._")
            lines.append("")
            return "\n".join(lines)

        for n in self.notes:
            ts = n.get("timestamp") or format_timestamp(float(n.get("timestamp_s", 0.0)))
            cats = note_categories(n)
            cats_str = " ".join(f"`[{c}]`" for c in cats)
            bid = n.get("beat_id") or ""
            comp = n.get("visual_component") or ""
            asset = n.get("asset_file") or ""
            headline = n.get("headline") or ""
            vmode = n.get("visual_mode") or ""
            vsrc = n.get("visual_source_id") or ""

            meta_parts: list[str] = []
            if bid:
                meta_parts.append(f"`{bid}`")
            detail_bits: list[str] = []
            if comp:
                detail_bits.append(comp)
            if vmode == "hold" and vsrc and vsrc != bid:
                detail_bits.append(f"holds `{vsrc}`")
            elif asset:
                detail_bits.append(f"`{asset}`")
            elif headline:
                detail_bits.append(f"*{headline}*")
            if detail_bits:
                meta_parts.append(f"({', '.join(detail_bits)})")

            meta_str = f" · {' '.join(meta_parts)}" if meta_parts else ""
            note_text = str(n.get("text") or "").replace("\r\n", "\n").strip()
            note_lines = note_text.splitlines()
            first_line = note_lines[0] if note_lines else ""

            lines.append(f"- [ ] **`{ts}`** {cats_str}{meta_str} — {first_line}")
            for extra in note_lines[1:]:
                lines.append(f"  {extra}")
            narration = str(n.get("narration") or "").strip()
            if narration:
                snippet = narration if len(narration) <= 140 else narration[:137].rstrip() + "..."
                lines.append(f'  - *Line:* "{snippet}"')

        lines.append("")
        return "\n".join(lines)

    def save(self) -> None:
        """Atomically write both JSON state and Markdown output."""
        self.md_path.parent.mkdir(parents=True, exist_ok=True)
        payload = {
            "episode": self.episode_name,
            "video": self.video_path.as_posix(),
            "updated_at": datetime.now().isoformat(timespec="seconds"),
            "notes": self.notes,
        }
        tmp_json = self.json_path.with_suffix(".json.tmp")
        tmp_json.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        tmp_json.replace(self.json_path)

        tmp_md = self.md_path.with_suffix(".md.tmp")
        tmp_md.write_text(self.render_markdown(), encoding="utf-8")
        tmp_md.replace(self.md_path)
