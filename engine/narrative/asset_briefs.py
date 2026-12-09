"""Generates episodes/<slug>/04_asset_briefs.md, enforces channel art direction, and validates grounded thumbnails."""

from __future__ import annotations

import re
from pathlib import Path

from engine.models import ChannelProfile, FactGraph, ShotType, Storyboard, ThumbnailConcept

_PRINT_EDITORIAL_BANNED_VISUAL_TERMS: tuple[str, ...] = (
    "dark slate",
    "dark moody",
    "black background",
    "dark background",
    "glowing neon",
    "neon wireframe",
    "glowing wireframe",
    "glowing radar",
    "glowing web",
    "cyberpunk",
    "subtle sparks",
    "sparks",
)

_SCALE_MULTIPLIERS: dict[str, float] = {
    "k": 1e3,
    "thousand": 1e3,
    "m": 1e6,
    "million": 1e6,
    "b": 1e9,
    "billion": 1e9,
    "t": 1e12,
    "trillion": 1e12,
}

_DOLLAR_TOKEN_RE = re.compile(
    r"\$\s*(\d{1,3}(?:,\d{3})+|\d+(?:\.\d+)?)\s*(k|m|b|t|thousand|million|billion|trillion)?\b",
    re.IGNORECASE,
)
_PCT_TOKEN_RE = re.compile(
    r"(?<![A-Za-z0-9])([+-]?\d+(?:\.\d+)?)\s*(%|percent)\b",
    re.IGNORECASE,
)


def _parse_scaled_number(num_str: str, scale_str: str | None) -> float:
    base = float(num_str.replace(",", ""))
    mult = _SCALE_MULTIPLIERS.get((scale_str or "").lower(), 1.0)
    return base * mult


def format_channel_art_direction(channel: ChannelProfile) -> str:
    """Format the active channel's YAML visual theme tokens into explicit art-direction instructions."""
    t = channel.theme
    palette_line = (
        f"Preset: `{t.preset}` | Background: `{t.bg}` | Surface: `{t.surface}` | Ink: `{t.ink}` | "
        f"Muted: `{t.muted}` | Rule: `{t.rule}` | Danger: `{t.danger}` | Positive: `{t.positive}` | "
        f"Warning: `{t.warning}` | Highlight: `{t.highlight}` | "
        f"Fonts: `{t.font_serif}` (serif), `{t.font_sans}` (sans), `{t.font_mono}` (mono) | "
        f"Paper Grain: `{t.paper_grain}`"
    )
    if t.preset == "print_editorial":
        return (
            f"Channel: {channel.name} (`{channel.slug}`)\n"
            f"{palette_line}\n"
            "PRINT EDITORIAL VISUAL RULES (NON-NEGOTIABLE):\n"
            f"- Every visual direction and thumbnail MUST stay strictly inside Warm Paper (`{t.bg}`) Print Editorial aesthetics "
            f"(The Economist / FT / WSJ print magazine graphics, tactile newsprint/filing clippings on `{t.surface}` paper, "
            f"daylight/studio editorial photography on warm light tones, archival ink `{t.ink}` drafting/cutaway illustrations "
            f"with crimson `{t.danger}`, ochre `{t.warning}`, and forest green `{t.positive}` accents).\n"
            "- STRICTLY BAN dark slate backgrounds, black/dark moody backgrounds, glowing neon wireframes, glowing radar/webs, "
            "sparks, or cyberpunk/sci-fi lighting."
        )
    return (
        f"Channel: {channel.name} (`{channel.slug}`)\n"
        f"{palette_line}\n"
        "TERMINAL DARK VISUAL RULES:\n"
        f"- Use crisp dark terminal aesthetics (`{t.bg}` / `{t.surface}`) with high-contrast `{t.ink}` typography "
        f"and technical `{t.highlight}` / `{t.danger}` / `{t.positive}` accents."
    )


def extract_grounded_dossier_numbers(facts: FactGraph) -> tuple[set[float], set[float]]:
    """Extract all grounded dollar amounts and percentage figures present in 01_dossier.json."""
    grounded_dollars: set[float] = set()
    grounded_pcts: set[float] = set()

    text_blobs: list[str] = [facts.hook_thesis]
    text_blobs.extend(facts.causal_mechanisms)
    text_blobs.extend(facts.verified_numbers.values())

    for f in facts.facts:
        text_blobs.append(f.claim)
        val_str = str(f.value)
        unit_low = (f.unit or "").lower()
        text_blobs.append(f"{val_str} {f.unit}")
        try:
            num = abs(float(val_str.replace(",", "").replace("$", "").replace("%", "").lstrip("+")))
            if "$" in val_str or "dollar" in unit_low:
                scale = next((k for k in _SCALE_MULTIPLIERS if k in unit_low), "")
                grounded_dollars.add(num * _SCALE_MULTIPLIERS.get(scale, 1.0))
            if "%" in val_str or "percent" in unit_low:
                grounded_pcts.add(num)
        except ValueError:
            pass

    for s in facts.series:
        text_blobs.append(s.title)
        text_blobs.append(s.axis_subtitle)
        if s.total_pct_change is not None:
            grounded_pcts.add(abs(float(s.total_pct_change)))
        if s.cagr_pct is not None:
            grounded_pcts.add(abs(float(s.cagr_pct)))
        unit_low = (s.unit or "").lower()
        for v in s.values:
            if "%" in unit_low or "percent" in unit_low:
                grounded_pcts.add(abs(float(v)))
            elif "$" in unit_low or "dollar" in unit_low:
                grounded_dollars.add(abs(float(v)))

    for m in facts.metrics.values():
        text_blobs.append(m.display_text)
        text_blobs.append(m.spoken_text)
        if "%" in m.display_unit or "%" in m.display_text:
            grounded_pcts.add(abs(float(m.value)))
        if "$" in m.display_unit or "$" in m.display_text:
            grounded_dollars.add(abs(float(m.value)))

    for mech in facts.mechanisms:
        text_blobs.append(mech.title)
        text_blobs.append(mech.summary)
        text_blobs.append(mech.key_stat)

    for cs in facts.cited_sources:
        text_blobs.append(cs.title)
        text_blobs.extend(cs.key_findings)

    joined = "\n".join(b for b in text_blobs if b)
    for dm in _DOLLAR_TOKEN_RE.finditer(joined):
        grounded_dollars.add(_parse_scaled_number(dm.group(1), dm.group(2)))
    for pm in _PCT_TOKEN_RE.finditer(joined):
        grounded_pcts.add(abs(float(pm.group(1))))

    return grounded_dollars, grounded_pcts


def find_ungrounded_thumbnail_numbers(text_overlay: str, facts: FactGraph) -> list[str]:
    """Return any $ or % tokens in a thumbnail text_overlay that are not grounded in 01_dossier.json."""
    grounded_dollars, grounded_pcts = extract_grounded_dossier_numbers(facts)
    ungrounded: list[str] = []

    for dm in _DOLLAR_TOKEN_RE.finditer(text_overlay or ""):
        val = _parse_scaled_number(dm.group(1), dm.group(2))
        if not any(abs(val - g) <= max(1.0, 0.01 * g) for g in grounded_dollars):
            ungrounded.append(dm.group(0).strip())

    for pm in _PCT_TOKEN_RE.finditer(text_overlay or ""):
        val = abs(float(pm.group(1)))
        if not any(abs(val - g) <= 0.6 for g in grounded_pcts):
            ungrounded.append(pm.group(0).strip())

    return ungrounded


def validate_thumbnail_concepts(
    concepts: list[ThumbnailConcept],
    facts: FactGraph | None,
    channel: ChannelProfile,
) -> list[str]:
    """Validate thumbnail concepts for FactGraph number grounding and active channel art direction."""
    errors: list[str] = []
    has_dossier_data = bool(
        facts and (facts.facts or facts.series or facts.mechanisms or facts.cited_sources or facts.verified_numbers)
    )
    for idx, tc in enumerate(concepts, start=1):
        if has_dossier_data and facts is not None:
            bad_nums = find_ungrounded_thumbnail_numbers(tc.text_overlay, facts)
            if bad_nums:
                errors.append(
                    f"[thumbnail_concept_{idx}] Ungrounded figure(s) {bad_nums} in text_overlay "
                    f"'{tc.text_overlay}' — every $ or % on a thumbnail must exist in 01_dossier.json "
                    "(otherwise use a non-numeric curiosity hook)."
                )
        if channel.theme.preset == "print_editorial":
            vis_low = tc.focal_visual.lower()
            for term in _PRINT_EDITORIAL_BANNED_VISUAL_TERMS:
                if term in vis_low:
                    errors.append(
                        f"[thumbnail_concept_{idx}] Off-brand '{term}' in focal_visual for "
                        f"print_editorial channel '{channel.slug}' (must use Warm Paper {channel.theme.bg} aesthetic)."
                    )
    return errors


def validate_visual_directions(storyboard: Storyboard) -> list[str]:
    """Ensure beat visual_direction strings honor the active channel's visual preset."""
    errors: list[str] = []
    if storyboard.channel_profile.theme.preset != "print_editorial":
        return errors
    bg = storyboard.channel_profile.theme.bg
    slug = storyboard.channel_profile.slug
    for beat in storyboard.beats:
        vd_low = (beat.visual_direction or "").lower()
        for term in _PRINT_EDITORIAL_BANNED_VISUAL_TERMS:
            if term in vd_low:
                errors.append(
                    f"[{beat.id}.visual_direction] Off-brand '{term}' for print_editorial channel "
                    f"'{slug}' (must stay in Warm Paper {bg} Print Editorial aesthetic)."
                )
    return errors


def write_asset_briefs_md(
    storyboard: Storyboard,
    facts: FactGraph,
    out_path: Path,
) -> Path:
    """Write actionable shotlist briefs for editorial_clipping & media_or_3d_hero beats + thumbnail concepts."""
    t = storyboard.channel_profile.theme
    lines: list[str] = [
        f"# Asset Briefs & Production Shotlist — {storyboard.title}",
        "",
        f"- **Topic:** {storyboard.topic}",
        f"- **Channel:** {storyboard.channel_profile.name} (`{storyboard.channel_profile.slug}`)",
        f"- **Art Direction:** `{t.preset}` — BG `{t.bg}`, Surface `{t.surface}`, Ink `{t.ink}`, Danger `{t.danger}`, Positive `{t.positive}`, Warning `{t.warning}` | Fonts: `{t.font_serif}` / `{t.font_sans}` / `{t.font_mono}`",
        f"- **Writer Model Used:** `{storyboard.writer_model_used or 'manual/external'}`",
        f"- **Total Beats in Chapter:** {len(storyboard.beats)}",
        "",
    ]

    if storyboard.chapter_outline:
        lines.append("## 1. Full Multi-Chapter Documentary Outline")
        lines.append("")
        for ch in storyboard.chapter_outline:
            mechs = ", ".join(ch.mechanisms_covered) if ch.mechanisms_covered else "-"
            lines.append(
                f"- **Chapter {ch.chapter_num}: {ch.title}** (~{ch.target_seconds}s) — "
                f"*{ch.key_question}* (Mechanisms: {mechs})"
            )
        lines.append("")

    external_beats = [
        b
        for b in storyboard.beats
        if b.shot_type in {ShotType.EDITORIAL_CLIPPING, ShotType.MEDIA_OR_3D_HERO}
    ]
    lines.append("## 2. External Asset & Hero Shot Briefs (`assets/` drop-ins)")
    lines.append("")
    if not external_beats:
        lines.append("_No external clipping or hero-media beats scheduled in this chapter._")
        lines.append("")
    else:
        for b in external_beats:
            kind_label = (
                "EDITORIAL CLIPPING (article / filing / PDF screenshot)"
                if b.shot_type == ShotType.EDITORIAL_CLIPPING
                else "MEDIA OR 3D HERO (real photo / editorial illustration / Blender clip)"
            )
            lines.append(f"### `{b.id}` — {b.headline} (`{b.shot_type.value}`, ~{b.target_seconds:.0f}s)")
            lines.append(f"- **Asset Type:** {kind_label}")
            lines.append(f"- **Narration Line:** \"{b.narration}\"")
            lines.append(
                f"- **Provenance:** {b.source_name}"
                + (f" ({b.dataset_or_date})" if b.dataset_or_date else "")
                + (f" — {b.source_url}" if b.source_url else "")
            )
            lines.append(f"- **Visual Direction:** {b.visual_direction or 'Match narration beat with clean print-editorial framing.'}")
            lines.append(f"- **Drop-in Path:** `assets/{b.id}.png` (or `.mp4` for Blender hero)")
            lines.append("")

    lines.append("## 3. Automated Remotion Data Beats (`data_chart` & `stat_callout`)")
    lines.append("")
    for b in storyboard.beats:
        if b.shot_type in {ShotType.DATA_CHART, ShotType.STAT_CALLOUT}:
            lines.append(
                f"- **`{b.id}`** (`{b.shot_type.value}`, ~{b.target_seconds:.0f}s): "
                f"{b.headline} — *Source:* {b.source_name}"
            )
    lines.append("")

    lines.append("## 4. YouTube Thumbnail Concepts (Single Focal Visual + 2–4 Word Curiosity Gap)")
    lines.append("")
    if storyboard.thumbnail_concepts:
        for idx, tc in enumerate(storyboard.thumbnail_concepts, start=1):
            lines.append(f"### Concept {idx}: {tc.concept_name}")
            lines.append(f"- **Focal Visual:** {tc.focal_visual}")
            lines.append(f"- **Text Overlay (2–4 words):** `{tc.text_overlay}`")
            lines.append(f"- **Curiosity Gap:** {tc.curiosity_gap}")
            lines.append(f"- **Why It Works:** {tc.why_it_works}")
            lines.append("")
    else:
        lines.append("_No thumbnail concepts generated yet._")
        lines.append("")

    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8")
    return out_path
