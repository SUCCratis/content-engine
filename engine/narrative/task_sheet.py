"""Zero-bloat human producer checklist generator (episodes/<slug>/YOUR_TASKS.md)."""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

from engine.models import Beat, ChannelProfile, ShotType, Storyboard

_CLIPPING_EXTS: tuple[str, ...] = (".png", ".jpg", ".jpeg", ".webp")
_HERO_EXTS: tuple[str, ...] = (".mp4", ".mov", ".webm", ".png", ".jpg", ".jpeg", ".webp")

_HEX_COLOR_RE = re.compile(r"\(\s*`?#[0-9A-Fa-f]{3,8}`?\s*\)|`?#[0-9A-Fa-f]{3,8}`?")
_FONT_TOKEN_RE = re.compile(
    r"`?(?:Newsreader|DM\s+Sans|IBM\s+Plex\s+Mono)`?(?:\s+(?:serif|sans|mono|monospace))?",
    re.IGNORECASE,
)


@dataclass
class TaskItemStatus:
    beat_id: str
    headline: str
    shot_type: ShotType
    expected_rel_path: str
    actual_rel_path: str | None
    ready: bool
    duration_sec: float
    brief: str
    highlight: str
    source_name: str
    source_url: str
    narration: str
    custom_component: str = ""


@dataclass
class TaskSheetSummary:
    episode_dir: Path
    out_path: Path
    title: str
    slug: str
    clippings: list[TaskItemStatus]
    heroes: list[TaskItemStatus]
    thumbnail_ready: bool
    thumbnail_rel_path: str | None
    automated_count: int
    ready_beat_assets: int
    total_beat_assets: int


def clean_visual_brief(text: str, max_sentences: int = 1) -> str:
    """Strip hex codes, font tokens, and redundant paper-grain boilerplate into crisp plain English."""
    cleaned = (text or "").strip()
    if not cleaned:
        return ""

    cleaned = _HEX_COLOR_RE.sub("", cleaned)
    cleaned = _FONT_TOKEN_RE.sub("", cleaned)
    cleaned = cleaned.replace("`", "")

    # Strip repetitive surface/grain clauses while keeping concrete physical subject matter
    boilerplate_patterns = (
        r",?\s*with\s+(?:subtle|fine)\s+(?:newsprint|tactile\s+)?paper\s+grain",
        r",?\s*rendered\s+in\s+crisp\s+ink\s+with\s+dividers\s+and\s+subtle\s+paper\s+grain",
        r"\s+over\s+(?:a\s+)?(?:warm\s+)?(?:paper\s+)?background",
        r"\s+on\s+(?:a\s+)?(?:warm\s+)?(?:paper\s+)?surface",
        r",?\s*(?:set\s+)?against\s+a\s+faint\s+hairline\s+grid",
    )
    for pat in boilerplate_patterns:
        cleaned = re.sub(pat, "", cleaned, flags=re.IGNORECASE)

    # Clean up prepositions/adjectives stranded by removed hex or font tokens
    cleaned = re.sub(r"\s{2,}", " ", cleaned)
    cleaned = re.sub(r"\b(on|over|in|with|by)\s+([,;:.])", r"\2", cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r"\b(?:light|muted|warm|crisp|archival|tactile|red-ink|bright-red)\s+(?=(?:ink|paper|card|background|dividers|rules|ribbon|headline|underline))", "", cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r"\bheadline\s+in\s+ink\b", "headline", cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r"\bin\s+ink\b", "in dark ink", cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r"\bon\s+paper\b", "on warm paper", cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r"\bover\s+paper\b", "on warm paper", cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r"\bwith\s+dividers\b", "with clean dividers", cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r"\bby\s+rules\b", "by thin divider rules", cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r"\bhighlight\s+blue\b", "blue", cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r"\s+([,.;:!?])", r"\1", cleaned)
    cleaned = re.sub(r",\s*\.", ".", cleaned)
    cleaned = re.sub(r",{2,}", ",", cleaned)
    cleaned = re.sub(r"\s{2,}", " ", cleaned).strip(" ,;-")

    if not cleaned:
        return ""

    sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+", cleaned) if s.strip()]
    chosen = " ".join(sentences[: max(1, max_sentences)]).strip()
    if chosen and chosen[0].islower():
        chosen = chosen[0].upper() + chosen[1:]
    if chosen and chosen[-1] not in ".!?":
        chosen += "."
    return chosen


def _find_matching_asset(assets_dir: Path, stem_name: str, exts: tuple[str, ...]) -> Path | None:
    if not assets_dir.exists():
        return None
    for ext in exts:
        for p in sorted(assets_dir.iterdir()):
            if p.is_file() and p.stem.lower() == stem_name.lower() and p.suffix.lower() == ext:
                return p
    return None


def _beat_duration_sec(beat: Beat, storyboard: Storyboard) -> float:
    if storyboard.total_frames > 0 and beat.duration_frames > 0 and storyboard.fps > 0:
        return round(beat.duration_frames / storyboard.fps, 1)
    return float(beat.target_seconds)


def scan_task_assets(storyboard: Storyboard, ep_dir: Path) -> TaskSheetSummary:
    """Inspect episodes/<slug>/assets/ against storyboard beats without modifying anything."""
    assets_dir = Path(ep_dir) / "assets"
    clippings: list[TaskItemStatus] = []
    heroes: list[TaskItemStatus] = []
    automated_count = 0

    for b in storyboard.beats:
        dur_s = _beat_duration_sec(b, storyboard)
        cue_phrase = b.cues[0].trigger_phrase if b.cues else str(b.data_payload.get("highlight_label", ""))
        src_name = re.sub(r"\s*\(Python computed\)", "", (b.source_name or b.source_line.replace("Source:", "")), flags=re.IGNORECASE).strip()

        if b.shot_type == ShotType.EDITORIAL_CLIPPING:
            found = _find_matching_asset(assets_dir, b.id, _CLIPPING_EXTS)
            clippings.append(
                TaskItemStatus(
                    beat_id=b.id,
                    headline=b.headline,
                    shot_type=b.shot_type,
                    expected_rel_path=f"assets/{b.id}.png",
                    actual_rel_path=f"assets/{found.name}" if found else None,
                    ready=found is not None,
                    duration_sec=dur_s,
                    brief=clean_visual_brief(b.visual_direction or b.headline, max_sentences=1),
                    highlight=cue_phrase,
                    source_name=src_name,
                    source_url=b.source_url,
                    narration=b.narration.strip(),
                )
            )
        elif b.shot_type == ShotType.MEDIA_OR_3D_HERO and str(b.data_payload.get("custom_component", "")).strip():
            name = str(b.data_payload["custom_component"]).strip()
            tsx = Path(ep_dir) / "custom" / f"{name}.tsx"
            heroes.append(
                TaskItemStatus(
                    beat_id=b.id,
                    headline=b.headline,
                    shot_type=b.shot_type,
                    expected_rel_path=f"custom/{name}.tsx",
                    actual_rel_path=f"custom/{name}.tsx" if tsx.exists() else None,
                    ready=tsx.exists(),
                    duration_sec=dur_s,
                    brief=str(b.data_payload.get("scene_brief") or clean_visual_brief(b.visual_direction or b.headline, max_sentences=2)),
                    highlight=cue_phrase,
                    source_name=src_name,
                    source_url=b.source_url,
                    narration=b.narration.strip(),
                    custom_component=name,
                )
            )
        elif b.shot_type == ShotType.MEDIA_OR_3D_HERO:
            found = _find_matching_asset(assets_dir, b.id, _HERO_EXTS)
            heroes.append(
                TaskItemStatus(
                    beat_id=b.id,
                    headline=b.headline,
                    shot_type=b.shot_type,
                    expected_rel_path=f"assets/{b.id}.mp4",
                    actual_rel_path=f"assets/{found.name}" if found else None,
                    ready=found is not None,
                    duration_sec=dur_s,
                    brief=clean_visual_brief(b.visual_direction or b.headline, max_sentences=2),
                    highlight=cue_phrase,
                    source_name=src_name,
                    source_url=b.source_url,
                    narration=b.narration.strip(),
                )
            )
        else:
            automated_count += 1

    thumb_found = _find_matching_asset(assets_dir, "thumbnail", _CLIPPING_EXTS)
    ready_count = sum(1 for item in clippings + heroes if item.ready)
    total_count = len(clippings) + len(heroes)

    return TaskSheetSummary(
        episode_dir=Path(ep_dir),
        out_path=Path(ep_dir) / "YOUR_TASKS.md",
        title=storyboard.title,
        slug=ep_dir.name,
        clippings=clippings,
        heroes=heroes,
        thumbnail_ready=thumb_found is not None,
        thumbnail_rel_path=f"assets/{thumb_found.name}" if thumb_found else None,
        automated_count=automated_count,
        ready_beat_assets=ready_count,
        total_beat_assets=total_count,
    )


def _format_palette_line(channel: ChannelProfile) -> str:
    t = channel.theme
    if t.preset == "print_editorial":
        return (
            f"- **Palette:** Warm Paper `{t.bg}` | Card `{t.surface}` | Ink `{t.ink}` "
            f"| Accent Red `{t.danger}` | Ochre `{t.warning}` | Green `{t.positive}`"
        )
    return (
        f"- **Palette:** Terminal BG `{t.bg}` | Surface `{t.surface}` | Ink `{t.ink}` "
        f"| Highlight `{t.highlight}` | Alert `{t.danger}` | Green `{t.positive}`"
    )


def render_command(ep_rel: str) -> str:
    """The run that re-renders an episode with its current narration (provider-neutral)."""
    return f"uv run python -m engine run {ep_rel} --from previews --to render --demo-llm --no-open"


def write_task_sheet_md(storyboard: Storyboard, ep_dir: Path) -> TaskSheetSummary:
    """Generate/refresh the zero-bloat human producer checklist at episodes/<slug>/YOUR_TASKS.md."""
    ep_dir = Path(ep_dir)
    summary = scan_task_assets(storyboard, ep_dir)
    ep_rel = f"episodes/{summary.slug}"
    thumb_state = "ready" if summary.thumbnail_ready else "missing"

    lines: list[str] = [
        f"# Producer Tasks — {summary.title}",
        f"- **Episode:** `{ep_rel}/`",
        f"- **Status:** {summary.ready_beat_assets}/{summary.total_beat_assets} beat assets ready | Thumbnail: {thumb_state}",
        f"- **Already automated by Remotion:** {summary.automated_count} chart/stat beats (no action needed).",
        "",
        "## 1. Screenshots / Clippings (`editorial_clipping`)",
        "_Capture real primary-source artifacts (regulatory filings, earnings tables, primary studies, or real redacted documents with verified numbers)—never fabricated mockups._",
        "",
    ]

    if not summary.clippings:
        lines.append("_None needed for this chapter._")
        lines.append("")
    else:
        for item in summary.clippings:
            box = "[x]" if item.ready else "[ ]"
            file_shown = item.actual_rel_path or item.expected_rel_path
            lines.append(f"- {box} **`{file_shown}`** (~{item.duration_sec:.0f}s)")
            lines.append(f"  - **What to capture:** {item.brief}")
            if item.highlight:
                lines.append(f"  - **Highlight:** `{item.highlight}`")
            if item.source_url:
                lines.append(f"  - **Source:** [{item.source_name or 'Source link'}]({item.source_url})")
            elif item.source_name:
                lines.append(f"  - **Source:** {item.source_name}")
            lines.append("")

    lines.extend([
        "## 2. Blender / Hero Visuals (`media_or_3d_hero`)",
        "",
    ])

    if not summary.heroes:
        lines.append("_None needed for this chapter._")
        lines.append("")
    else:
        for item in summary.heroes:
            box = "[x]" if item.ready else "[ ]"
            if item.actual_rel_path:
                lines.append(f"- {box} **`{item.actual_rel_path}`**")
            else:
                # Keep the path copy-pasteable; alternatives go outside the code span.
                lines.append(f"- {box} **`{item.expected_rel_path}`** (or `.png` / `.mov` / `.webm`)")
            if item.custom_component:
                lines.append(
                    f"  - **Custom scene** (React/Remotion component `{item.custom_component}`, ~{item.duration_sec:.0f}s; "
                    "props: beat, theme, fonts, cueLocalFrame, semanticColor)"
                )
            else:
                lines.append(
                    f"  - **Export specs:** `1920x1080 | {storyboard.fps}fps | ~{item.duration_sec:.0f}s | muted`"
                )
                lines.append(
                    f"  - **Quick option (paid, ~$0.03):** `uv run python -m engine art episodes/{Path(summary.episode_dir).name} --beats {item.beat_id}`"
                )
            lines.append(f"  - **Shot:** {item.brief}")
            lines.append(f"  - **Plays over line:** \"{item.narration}\"")
            lines.append("")

    lines.extend([
        "## 3. Thumbnail (Pick 1, save as `assets/thumbnail.png` at `1280x720`)",
        "",
        "| Option | Text (2–4 words) | Visual |",
        "| --- | --- | --- |",
    ])
    if storyboard.thumbnail_concepts:
        for idx, tc in enumerate(storyboard.thumbnail_concepts, start=1):
            short_vis = clean_visual_brief(tc.focal_visual, max_sentences=1).replace("|", "-")
            overlay = tc.text_overlay.strip().replace("|", "-")
            lines.append(f"| Concept {idx} | `{overlay}` | {short_vis} |")
    else:
        lines.append("| Concept 1 | `ADD HOOK` | One clean editorial focal visual matching the chapter thesis. |")
    lines.append("")

    t = storyboard.channel_profile.theme
    look_desc = (
        "daylight print-editorial look, tactile paper/card framing, no dark neon"
        if t.preset == "print_editorial"
        else "crisp dark-terminal look with sharp technical accents"
    )
    lines.extend([
        "## 4. Style Cheatsheet",
        _format_palette_line(storyboard.channel_profile),
        f"- **Look & Fonts:** {t.font_serif} / {t.font_sans} / {t.font_mono} — {look_desc}.",
        "",
        "## 5. What to Run Next",
        "_The voice comes from `AUDIO_PROVIDER` in `.env`; these commands don't override it._",
        "",
        f"- **After adding assets** (reuses the existing narration, no TTS calls):",
        "  ```powershell",
        f"  {render_command(ep_rel)}",
        "  ```",
        "- **Only after changing the script, voice or audio provider** (re-voices changed beats):",
        "  ```powershell",
        f"  uv run python -m engine run {ep_rel} --from audio --to render --demo-llm --no-open",
        "  ```",
        "- Quit any video player showing `final/video_16x9.mp4` first; the run stops if the file is locked.",
        "",
    ])

    summary.out_path.write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8")
    return summary
