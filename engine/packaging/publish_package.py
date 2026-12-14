"""Deterministic YouTube publish-package compiler (`engine package <episode>`).

Compiles `episodes/<slug>/09_publish_package.md` directly from verified pipeline artifacts:
- `main_props.json` (fallback: `04_storyboard.json`): exact runtime, outro window, chapter timestamps
- `03_script.md`: human chapter headings per beat
- `01_dossier.json`: deduplicated primary-source bibliography and dataset/series IDs
- `assets/NOTES.md` (and optional `assets/ATTRIBUTION.md`): required legal / CC-BY credits
- `assets/thumbnail*.*`: ready-to-upload thumbnail inventory with pixel dimensions
- `06_qa_report.md`: latest post-render QA pass/warn/fail summary

Zero LLM calls, strictly channel- and topic-agnostic.
"""

from __future__ import annotations

import json
import re
import struct
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any


@dataclass
class ChapterEntry:
    timestamp: str
    seconds: int
    title: str
    beat_id: str


@dataclass
class SourceEntry:
    url: str
    label: str
    dataset_or_date: str = ""


@dataclass
class ThumbnailAsset:
    rel_path: str
    width: int | None = None
    height: int | None = None


@dataclass
class PublishPackage:
    slug: str
    title: str
    channel_name: str
    channel_slug: str
    topic: str
    hook_thesis: str
    outro_line: str
    fps: int
    total_frames: int
    outro_start_frame: int
    outro_frames: int
    timestamps_verified: bool
    chapters: list[ChapterEntry] = field(default_factory=list)
    sources: list[SourceEntry] = field(default_factory=list)
    attributions: list[str] = field(default_factory=list)
    thumbnails: list[ThumbnailAsset] = field(default_factory=list)
    qa_summary: str = ""

    @property
    def runtime_seconds(self) -> float:
        return self.total_frames / max(1, self.fps)


_CHAPTER_PREFIX_RE = re.compile(r"^(?:Chapter\s+\d+\s*[—:\-–]\s*|\d+\s*/\s*)", re.IGNORECASE)
_REQUIRED_HEADING_RE = re.compile(r"(?:required\s+credit|attribution|license|cc-by)", re.IGNORECASE)
_NO_CREDIT_HEADING_RE = re.compile(r"(?:no\s+credit\s+required|\bcc0\b)", re.IGNORECASE)
_CC_BY_LINE_RE = re.compile(r"(?:cc[- ]?by|creativecommons\.org/licenses/by)", re.IGNORECASE)


def format_timestamp(seconds: float) -> str:
    """Format seconds as YouTube chapter timestamp (`MM:SS` or `H:MM:SS`)."""
    whole = max(0, int(round(seconds)))
    hours, rem = divmod(whole, 3600)
    mins, secs = divmod(rem, 60)
    if hours > 0:
        return f"{hours}:{mins:02d}:{secs:02d}"
    return f"{mins:02d}:{secs:02d}"


def _clean_chapter_title(raw: str) -> str:
    cleaned = _CHAPTER_PREFIX_RE.sub("", (raw or "").strip()).strip()
    return cleaned or (raw or "").strip()


def _parse_script_chapters(script_path: Path) -> dict[str, str]:
    """Map beat_id -> Chapter header string from `03_script.md`."""
    if not script_path.exists():
        return {}
    mapping: dict[str, str] = {}
    current_beat: str | None = None
    for line in script_path.read_text(encoding="utf-8").splitlines():
        stripped = line.strip()
        if stripped.startswith("## Beat:"):
            head = stripped[len("## Beat:") :].split("|", 1)[0].strip()
            current_beat = head or None
        elif stripped.startswith("Chapter:") and current_beat:
            mapping[current_beat] = stripped[len("Chapter:") :].strip()
    return mapping


def _extract_chapters(
    beats: list[dict[str, Any]],
    fps: int,
    script_chapters: dict[str, str],
) -> list[ChapterEntry]:
    """Build YouTube-valid chapter list ordered by first appearance in `beats`."""
    chapters: list[ChapterEntry] = []
    seen_titles: set[str] = set()
    running_frames = 0
    for idx, beat in enumerate(beats):
        bid = str(beat.get("id") or f"b{idx + 1}")
        raw_ch = script_chapters.get(bid) or str(beat.get("chapter_label") or "").strip()
        title = _clean_chapter_title(raw_ch)
        start_f = beat.get("start_frame")
        if start_f is None:
            start_f = running_frames
            dur_f = beat.get("duration_frames")
            if dur_f is None:
                dur_f = int(round(float(beat.get("target_seconds") or 6.0) * fps))
            running_frames += int(dur_f)
        if not title:
            continue
        key = title.lower()
        if key in seen_titles:
            continue
        seen_titles.add(key)
        sec = int(round(int(start_f) / max(1, fps)))
        # YouTube requires the very first chapter to start at 00:00.
        if not chapters:
            sec = 0
        chapters.append(
            ChapterEntry(
                timestamp=format_timestamp(sec),
                seconds=sec,
                title=title,
                beat_id=bid,
            )
        )
    return chapters


def _norm_url(url: str) -> str:
    return (url or "").strip().rstrip("/")


def _extract_sources(
    dossier: dict[str, Any],
    beats: list[dict[str, Any]],
) -> list[SourceEntry]:
    """Deduplicate verified primary-source URLs across dossier & beats without inventing metadata."""
    by_url: dict[str, SourceEntry] = {}
    order: list[str] = []

    def add(url: str, label: str, dataset_or_date: str = "") -> None:
        clean_url = (url or "").strip()
        if not clean_url.startswith(("http://", "https://")):
            return
        key = _norm_url(clean_url)
        clean_label = re.sub(r"\s+", " ", (label or "").strip())
        clean_ds = re.sub(r"\s+", " ", (dataset_or_date or "").strip())
        if key not in by_url:
            by_url[key] = SourceEntry(url=clean_url, label=clean_label or clean_url, dataset_or_date=clean_ds)
            order.append(key)
        else:
            existing = by_url[key]
            # Prefer a more descriptive label or richer dataset tag when merging duplicates
            if len(clean_label) > len(existing.label) and existing.label == existing.url:
                existing.label = clean_label
            elif clean_label and existing.label and ", " not in existing.label and ", " in clean_label:
                existing.label = clean_label
            if clean_ds and not existing.dataset_or_date:
                existing.dataset_or_date = clean_ds

    # 1. Verified single-series datasets first (cleaner per-URL metadata), then composite/comparison series
    all_series = dossier.get("series") or []

    def _is_composite(s: dict[str, Any]) -> bool:
        return bool(s.get("secondary_values")) or "," in str(s.get("series_id") or "")

    ordered_series = [s for s in all_series if not _is_composite(s)] + [
        s for s in all_series if _is_composite(s)
    ]
    for s in ordered_series:
        url = str(s.get("source_url") or "")
        src = str(s.get("source_name") or s.get("provider") or "").strip()
        title = str(s.get("title") or "").strip()
        sid = str(s.get("series_id") or "").strip()
        ds = str(s.get("dataset_or_date") or "").strip()
        label = f"{src}, {title}" if src and title else (src or title)
        if sid and sid.lower() not in label.lower() and sid.lower() not in ds.lower() and "," not in sid and not sid.startswith(("mech_", "fact_")):
            ds = f"{sid} ({ds})" if ds else sid
        add(url, label, ds)

    # 2. Cited articles & institutional reports
    for cs in dossier.get("cited_sources") or []:
        url = str(cs.get("url") or "")
        pub = str(cs.get("publisher") or "").strip()
        title = str(cs.get("title") or "").strip()
        date = str(cs.get("date") or "").strip()
        label = f"{pub}, {title}" if pub and title else (pub or title)
        add(url, label, date)

    # 3. Individual grounded facts (captures extra series like CUUR0000SETE or studies)
    for f in dossier.get("facts") or []:
        url = str(f.get("source_url") or "")
        src = str(f.get("source_name") or "").strip()
        ds = str(f.get("dataset_or_date") or "").strip()
        add(url, src, ds)

    # 4. Top-level dossier sources & mechanisms
    for item in (dossier.get("sources") or []) + (dossier.get("mechanisms") or []):
        url = str(item.get("url") or item.get("source_url") or "")
        name = str(item.get("name") or item.get("source_name") or "").strip()
        title = str(item.get("title") or "").strip()
        ds = str(item.get("dataset_or_date") or "").strip()
        label = f"{name}, {title}" if name and title and title.lower() not in name.lower() else (name or title)
        add(url, label, ds)

    # 5. Any beat-level primary URL not already captured
    for b in beats:
        url = str(b.get("source_url") or "")
        name = str(b.get("source_name") or "").strip()
        ds = str(b.get("dataset_or_date") or "").strip()
        add(url, name, ds)

    return [by_url[k] for k in order]


def extract_attributions(episode_dir: Path) -> list[str]:
    """Extract required legal / CC-BY attribution lines from `assets/NOTES.md` and `assets/ATTRIBUTION.md`."""
    candidates = [
        episode_dir / "assets" / "NOTES.md",
        episode_dir / "assets" / "ATTRIBUTION.md",
    ]
    credits: list[str] = []
    seen: set[str] = set()

    for path in candidates:
        if not path.exists():
            continue
        lines = path.read_text(encoding="utf-8").splitlines()
        in_required_section = False
        section_level = 0
        in_no_credit_section = False
        no_credit_level = 0

        for raw_line in lines:
            stripped = raw_line.strip()
            heading_match = re.match(r"^(#{1,6})\s+(.+)$", stripped)
            if heading_match:
                level = len(heading_match.group(1))
                heading_text = heading_match.group(2).strip()
                if in_required_section and level <= section_level:
                    in_required_section = False
                if in_no_credit_section and level <= no_credit_level:
                    in_no_credit_section = False
                if _NO_CREDIT_HEADING_RE.search(heading_text):
                    in_no_credit_section = True
                    no_credit_level = level
                    in_required_section = False
                elif _REQUIRED_HEADING_RE.search(heading_text):
                    in_required_section = True
                    section_level = level
                continue

            if not stripped or stripped.startswith("<!--"):
                continue

            # Inside a Required Credit section, keep actual attribution lines (skip internal-only usage notes
            # that don't carry a URL or license notice if a primary credit line was already captured).
            if in_required_section:
                if stripped.lower().startswith("used in ") and not _CC_BY_LINE_RE.search(stripped):
                    continue
                clean = stripped.lstrip("-•* ").strip()
                if clean and clean.lower() not in seen:
                    seen.add(clean.lower())
                    credits.append(clean)
            elif not in_no_credit_section and _CC_BY_LINE_RE.search(stripped):
                # Fallback: standalone CC-BY credit outside a "no credit required" section
                if "see top of this file" in stripped.lower():
                    continue
                clean = stripped.lstrip("-•* ").strip()
                if clean and clean.lower() not in seen:
                    seen.add(clean.lower())
                    credits.append(clean)

    return credits


def _read_image_dimensions(path: Path) -> tuple[int | None, int | None]:
    """Read PNG or JPEG dimensions from file headers without external dependencies."""
    try:
        data = path.read_bytes()
        # PNG signature + IHDR
        if len(data) >= 24 and data[:8] == b"\x89PNG\r\n\x1a\n":
            w, h = struct.unpack(">II", data[16:24])
            return int(w), int(h)
        # JPEG SOF markers
        if len(data) >= 4 and data[:2] == b"\xff\xd8":
            i = 2
            while i + 9 < len(data):
                if data[i] != 0xFF:
                    i += 1
                    continue
                marker = data[i + 1]
                if marker in (0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF):
                    h, w = struct.unpack(">HH", data[i + 5 : i + 9])
                    return int(w), int(h)
                if i + 4 >= len(data):
                    break
                seg_len = struct.unpack(">H", data[i + 2 : i + 4])[0]
                if seg_len < 2:
                    break
                i += 2 + seg_len
    except OSError:
        pass
    return None, None


def _scan_thumbnails(episode_dir: Path) -> list[ThumbnailAsset]:
    assets_dir = episode_dir / "assets"
    if not assets_dir.exists():
        return []
    found: list[ThumbnailAsset] = []
    exts = {".png", ".jpg", ".jpeg", ".webp"}
    for p in sorted(assets_dir.iterdir()):
        if not p.is_file() or p.suffix.lower() not in exts:
            continue
        if not p.stem.lower().startswith("thumbnail"):
            continue
        w, h = _read_image_dimensions(p)
        found.append(ThumbnailAsset(rel_path=f"assets/{p.name}", width=w, height=h))
    return found


def _read_qa_summary(episode_dir: Path) -> str:
    qa_path = episode_dir / "06_qa_report.md"
    if not qa_path.exists():
        return "Not run yet (`06_qa_report.md` missing)"
    for line in qa_path.read_text(encoding="utf-8").splitlines():
        s = line.strip()
        if s.startswith("**PASS**") or s.startswith("**FAIL**"):
            return s.replace("**", "")
    return "Present (`06_qa_report.md`)"


def _load_live_channel_yaml(channel_slug: str, channels_dir: Path | None) -> dict[str, Any]:
    """Read live display metadata (`name`, `monogram`, `bookends.outro_line`) from `channels/<slug>.yaml`."""
    if not channel_slug or not channels_dir:
        return {}
    yaml_path = channels_dir / f"{channel_slug}.yaml"
    if not yaml_path.exists():
        return {}
    try:
        import yaml

        raw = yaml.safe_load(yaml_path.read_text(encoding="utf-8"))
        return raw if isinstance(raw, dict) else {}
    except Exception:
        return {}


def build_publish_package(episode_dir: Path, channels_dir: Path | None = None) -> PublishPackage:
    """Compile a structured PublishPackage deterministically from episode files."""
    ep_dir = episode_dir.resolve()
    props_path = ep_dir / "main_props.json"
    storyboard_path = ep_dir / "04_storyboard.json"
    dossier_path = ep_dir / "01_dossier.json"

    props: dict[str, Any] = {}
    timestamps_verified = False
    if props_path.exists():
        props = json.loads(props_path.read_text(encoding="utf-8"))
        timestamps_verified = True
    elif storyboard_path.exists():
        props = json.loads(storyboard_path.read_text(encoding="utf-8"))
    else:
        raise FileNotFoundError(
            f"Neither main_props.json nor 04_storyboard.json found in {ep_dir}; run storyboard/render first."
        )

    dossier: dict[str, Any] = (
        json.loads(dossier_path.read_text(encoding="utf-8")) if dossier_path.exists() else {}
    )
    ep_meta: dict[str, Any] = (
        json.loads((ep_dir / "episode.json").read_text(encoding="utf-8"))
        if (ep_dir / "episode.json").exists()
        else {}
    )

    beats: list[dict[str, Any]] = props.get("beats") or []
    fps = int(props.get("fps") or 30)
    outro_frames = int(props.get("outro_frames") or 0)
    last_beat_end = max(
        (int(b.get("start_frame") or 0) + int(b.get("duration_frames") or 0) for b in beats),
        default=0,
    )
    total_frames = int(props.get("total_frames") or (last_beat_end + outro_frames))
    outro_start_frame = int(props.get("outro_start_frame") or (max(0, total_frames - outro_frames) if outro_frames else total_frames))

    ch_profile = props.get("channel_profile") or {}
    channel_slug = str(ep_meta.get("channel") or ch_profile.get("slug") or "")
    # Prefer live channels/<slug>.yaml over stale cached snapshots in main_props.json
    resolved_channels_dir = channels_dir
    if resolved_channels_dir is None:
        candidate = ep_dir.parent.parent / "channels"
        if candidate.is_dir():
            resolved_channels_dir = candidate
    live_ch = _load_live_channel_yaml(channel_slug, resolved_channels_dir)
    live_bookends = live_ch.get("bookends") if isinstance(live_ch.get("bookends"), dict) else {}
    bookends = ch_profile.get("bookends") or {}

    channel_name = str(live_ch.get("name") or ch_profile.get("name") or channel_slug or "Channel").strip()
    outro_line = str(live_bookends.get("outro_line") or bookends.get("outro_line") or "").strip()

    title = str(props.get("title") or dossier.get("topic") or ep_dir.name).strip()
    topic = str(props.get("topic") or dossier.get("topic") or title).strip()
    hook_thesis = str(dossier.get("hook_thesis") or "").strip()

    script_chapters = _parse_script_chapters(ep_dir / "03_script.md")
    chapters = _extract_chapters(beats, fps, script_chapters)
    sources = _extract_sources(dossier, beats)
    attributions = extract_attributions(ep_dir)
    thumbnails = _scan_thumbnails(ep_dir)
    qa_summary = _read_qa_summary(ep_dir)

    return PublishPackage(
        slug=ep_dir.name,
        title=title,
        channel_name=channel_name,
        channel_slug=channel_slug,
        topic=topic,
        hook_thesis=hook_thesis,
        outro_line=outro_line,
        fps=fps,
        total_frames=total_frames,
        outro_start_frame=outro_start_frame,
        outro_frames=outro_frames,
        timestamps_verified=timestamps_verified,
        chapters=chapters,
        sources=sources,
        attributions=attributions,
        thumbnails=thumbnails,
        qa_summary=qa_summary,
    )


def render_publish_package_markdown(pkg: PublishPackage) -> str:
    """Format a PublishPackage into a ready-to-paste `09_publish_package.md` document."""
    runtime_str = format_timestamp(pkg.runtime_seconds)
    outro_start_str = format_timestamp(pkg.outro_start_frame / max(1, pkg.fps))
    outro_dur = pkg.outro_frames / max(1, pkg.fps)
    ts_note = "verified from `main_props.json`" if pkg.timestamps_verified else "estimated from `04_storyboard.json` (render before publishing)"

    # Build clean, plain copy-paste YouTube description block (zero em dashes or bullet clutter)
    desc_lines: list[str] = []
    if pkg.hook_thesis:
        desc_lines.append(pkg.hook_thesis.replace("—", ", "))
        desc_lines.append("")

    if pkg.chapters:
        desc_lines.append("Chapters")
        for ch in pkg.chapters:
            desc_lines.append(f"{ch.timestamp} {ch.title}")
        desc_lines.append("")

    if pkg.sources:
        desc_lines.append("Sources & data")
        for src in pkg.sources:
            ds = src.dataset_or_date
            if ds and ", " in src.label:
                title_part = src.label.split(", ", 1)[1].strip()
                if title_part and ds.lower().startswith(title_part.lower()):
                    ds = ds[len(title_part) :].strip(" ()—:-")
            meta = f" ({ds})" if ds and ds.lower() not in src.label.lower() else ""
            desc_lines.append(f"{src.label}{meta}")
            desc_lines.append(src.url)
            desc_lines.append("")

    if pkg.attributions:
        desc_lines.append("Credits")
        for credit in pkg.attributions:
            desc_lines.append(credit)
        desc_lines.append("")

    desc_lines.append(f"{pkg.channel_name}. Not financial, legal, or investment advice.")

    description_block = "\n".join(desc_lines).strip()

    # Build full markdown document
    out: list[str] = [
        f"# Publish Package — {pkg.title}",
        "",
        "## Release Telemetry",
        f"- **Channel:** {pkg.channel_name}" + (f" (`{pkg.channel_slug}`)" if pkg.channel_slug else ""),
        f"- **Episode Slug:** `{pkg.slug}`",
        f"- **Runtime:** `{runtime_str}` ({pkg.total_frames:,} frames @ {pkg.fps} fps; timestamps {ts_note})",
        (
            f"- **End-Screen Window:** `{outro_start_str}–{runtime_str}` ({outro_dur:.1f}s clean `OutroCard`)"
            if pkg.outro_frames > 0
            else "- **End-Screen Window:** None (`outro_frames = 0`)"
        ),
        f"- **Post-Render QA:** {pkg.qa_summary}",
        f"- **Title Length:** {len(pkg.title)} chars" + (" (mobile-safe ≤ 60)" if len(pkg.title) <= 60 else " (consider tightening ≤ 60 chars to avoid mobile truncation)"),
        "",
        "## Copy-Paste YouTube Description",
        "```text",
        description_block,
        "```",
        "",
        "## Chapters",
    ]

    if pkg.chapters:
        out.append("| Time | Chapter | Opening Beat |")
        out.append("|---|---|---|")
        for ch in pkg.chapters:
            out.append(f"| `{ch.timestamp}` | {ch.title} | `{ch.beat_id}` |")
    else:
        out.append("_No chapter headings found._")

    out.extend(["", "## Thumbnail Inventory (`assets/`)"] )
    if pkg.thumbnails:
        out.append("| File | Dimensions |")
        out.append("|---|---|")
        for th in pkg.thumbnails:
            dims = f"{th.width}×{th.height}" if th.width and th.height else "unknown"
            out.append(f"| `{th.rel_path}` | {dims} |")
    else:
        out.append("_No `assets/thumbnail*.*` files found._")

    out.extend(["", "## Required Attributions & Legal Credits"])
    if pkg.attributions:
        for credit in pkg.attributions:
            out.append(f"- {credit}")
    else:
        out.append("_None detected in `assets/NOTES.md` or `assets/ATTRIBUTION.md`._")

    out.extend([
        "",
        "## Pre-Upload Checklist",
        "- [ ] Confirm title and thumbnail do not repeat the exact same phrase or stat.",
        "- [ ] Upload 2–3 distinct thumbnails in YouTube **Test & Compare** (check mobile readability at 168px).",
        "- [ ] Verify all primary source links and required attributions in the description.",
        f"- [ ] Place YouTube End-Screen elements cleanly inside `{outro_start_str}–{runtime_str}`." if pkg.outro_frames > 0 else "- [ ] Confirm end-screen placement.",
        "- [ ] Publish during peak Tier-1 window (Tue–Thu, 10:00–11:30 AM US Eastern) and post the pinned editorial note immediately.",
        "",
    ])

    return "\n".join(out)


def write_publish_package(
    episode_dir: Path,
    out_path: Path | None = None,
    channels_dir: Path | None = None,
) -> tuple[PublishPackage, Path]:
    """Build and write `09_publish_package.md` inside `episode_dir` (or custom `out_path`)."""
    pkg = build_publish_package(episode_dir, channels_dir=channels_dir)
    target = out_path or (episode_dir.resolve() / "09_publish_package.md")
    target.write_text(render_publish_package_markdown(pkg), encoding="utf-8")
    return pkg, target
