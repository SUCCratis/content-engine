"""Human-editable Markdown serializer, wrapper stripper, manual stub writer, and strict parser for 03_script.md."""

from __future__ import annotations

import re
from pathlib import Path

from engine.models import (
    Beat,
    ChannelProfile,
    CueSpec,
    FactGraph,
    SfxCue,
    ShotType,
    Storyboard,
    ThumbnailSpec,
    VisualComponentType,
)

# Supports both v3 shot-based header and v2.5 component-based header seamlessly
_BEAT_HEADER_RE = re.compile(
    r"^##\s+Beat:\s*(?P<id>[^\s|]+)(?P<rest>.*)$",
    re.IGNORECASE,
)
_KV_RE = re.compile(r"(?P<k>[a-zA-Z_]+)=(?P<v>[^\s|]+)")
_CUE_LINE_RE = re.compile(
    r"^\[CUE\s+stage=(?P<stage>\d+)\s+action=(?P<action>[^\s\]]+)(?:\s+sfx=(?P<sfx>[^\s\]]+))?\]:\s*(?P<phrase>.+)$",
    re.IGNORECASE,
)

_SHOT_TO_COMPONENT: dict[ShotType, VisualComponentType] = {
    ShotType.DATA_CHART: VisualComponentType.MULTI_SERIES_CHART,
    ShotType.STAT_CALLOUT: VisualComponentType.STAT_CALLOUT,
    ShotType.EDITORIAL_CLIPPING: VisualComponentType.EDITORIAL_CLIPPING,
    ShotType.MEDIA_OR_3D_HERO: VisualComponentType.MEDIA_OR_3D_HERO,
}

_SFX_ALIASES: dict[str, SfxCue] = {
    "whoosh_soft": SfxCue.WHOOSH,
    "chime": SfxCue.SOFT_CLICK,
    "low_thud": SfxCue.THUD,
    "soft_hit": SfxCue.THUD,
}


def strip_script_wrappers(raw_text: str) -> str:
    """Strip HTML comments (<!-- ... -->) and stray outer markdown code fences pasted from chat UIs."""
    no_comments = re.sub(r"<!--[\s\S]*?-->", "", raw_text)
    cleaned = no_comments.strip()

    # Strip outer ```markdown ... ``` or ``` ... ``` wrapper if present
    fence_match = re.match(r"^```[a-zA-Z0-9_-]*\s*\n([\s\S]*?)\n```\s*$", cleaned)
    if fence_match:
        cleaned = fence_match.group(1).strip()
    return cleaned


def write_manual_script_stub(
    script_path: Path,
    prompt_path: Path,
    episode_dir_rel: str,
) -> Path:
    """Create a concise (~10-line) 03_script.md stub if it does not already exist."""
    script_path = Path(script_path)
    if script_path.exists():
        return script_path

    stub = (
        "<!--\n"
        "  03_script.md — Final spoken documentary script destination.\n"
        f"  Prompt package: {prompt_path}\n"
        "  Beat header format: ## Beat: b01_hook | shot=stat_callout | act=hook | pause=450ms | duration=6s\n"
        "  Include Chapter:, Headline:, Source:, SourceURL:, VisualDirection:, narration prose, and [CUE ...] lines.\n"
        "  data_chart / stat_callout beats also need a Data: line with a ref from the prompt's DATA INVENTORY.\n"
        f"  Resume after pasting: uv run python -m engine.cli run {episode_dir_rel} --from validate-script\n"
        "-->\n"
        "<!-- PASTE_SCRIPT_BELOW -->\n"
    )
    script_path.parent.mkdir(parents=True, exist_ok=True)
    script_path.write_text(stub, encoding="utf-8")
    return script_path


def _isolate_beat_cues(beat: Beat, all_beats: list[Beat]) -> list[CueSpec]:
    """Return ONLY deduplicated cues belonging to `beat`, stripping any foreign cues from other beats."""
    other_beat_ids = {b.id for b in all_beats} - {beat.id}
    other_narrations = [b.narration.lower() for b in all_beats if b.id != beat.id and b.narration]
    narr_low = beat.narration.lower()

    isolated: list[CueSpec] = []
    seen_keys: set[tuple[int, str]] = set()
    for cue in beat.cues:
        phrase_clean = cue.trigger_phrase.strip()
        phrase_low = phrase_clean.lower()
        key = (cue.stage, phrase_low)
        if key in seen_keys:
            continue
        if any(cue.id.startswith(f"{oid}_") for oid in other_beat_ids):
            continue
        if narr_low and phrase_low and phrase_low not in narr_low:
            if any(phrase_low in other_n for other_n in other_narrations):
                continue
        seen_keys.add(key)
        isolated.append(cue.model_copy(deep=True))
    return isolated


def write_script_md(storyboard: Storyboard, out_path: Path) -> Path:
    """Write a clean, human-editable 03_script.md separating narration from visual & provenance metadata."""
    lines: list[str] = [
        f"# {storyboard.title}",
        f"<!-- channel: {storyboard.channel_profile.slug} | topic: {storyboard.topic} -->",
        "",
    ]
    for beat in storyboard.beats:
        lines.append(
            f"## Beat: {beat.id} | shot={beat.shot_type.value} | component={beat.visual_component.value} "
            f"| act={beat.act} | pause={beat.pause_after_ms}ms | duration={beat.target_seconds:.0f}s"
        )
        lines.append(f"Chapter: {beat.chapter_label}")
        lines.append(f"Headline: {beat.headline}")
        if beat.sublabel:
            lines.append(f"Sublabel: {beat.sublabel}")
        if beat.source_name or beat.source_line:
            lines.append(f"Source: {beat.source_name or beat.source_line}")
        if beat.source_url:
            lines.append(f"SourceURL: {beat.source_url}")
        if beat.dataset_or_date:
            lines.append(f"DatasetOrDate: {beat.dataset_or_date}")
        if beat.data_ref:
            lines.append(f"Data: {beat.data_ref}")
        if beat.voice:
            lines.append(f"Voice: {beat.voice}")
        if beat.visual:
            lines.append(f"Visual: {beat.visual}")
        if beat.visual_direction:
            lines.append(f"VisualDirection: {beat.visual_direction}")
        if beat.visual_component == VisualComponentType.CUSTOM_SCENE:
            lines.append(f"CustomComponent: {beat.data_payload.get('custom_component', '')}")
            if beat.data_payload.get("scene_brief"):
                lines.append(f"SceneBrief: {beat.data_payload['scene_brief']}")
        elif beat.data_payload.get("asset_file") and not str(beat.data_payload["asset_file"]).startswith("episode_assets/"):
            lines.append(f"AssetFile: {beat.data_payload.get('asset_file', '')}")
        if beat.data_payload.get("recap_beats"):
            lines.append(f"Recap: {', '.join(beat.data_payload['recap_beats'])}")
        if beat.data_payload.get("highlight_band"):
            hb = beat.data_payload["highlight_band"]
            lbl = hb.get("label", "")
            lines.append(f"HighlightBand: {hb.get('yPct', 36)},{hb.get('hPct', 24)},{lbl}")
        lines.append("")
        lines.append(beat.narration.strip())
        lines.append("")
        for cue in _isolate_beat_cues(beat, storyboard.beats):
            sfx_part = f" sfx={cue.sfx_cue.value}" if cue.sfx_cue else ""
            lines.append(f"[CUE stage={cue.stage} action={cue.action}{sfx_part}]: {cue.trigger_phrase}")
        lines.append("")

    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8")
    return out_path


def _short_headline(title: str, limit: int = 32) -> str:
    """Upper-case title cut at a word boundary (never mid-number), without a dangling connector."""
    words, out = title.upper().split(), []
    for w in words:
        if len(" ".join(out + [w])) > limit:
            break
        out.append(w)
    while out and out[-1].strip("(,") in {"AND", "OR", "THE", "OF", "TO", "A", "WHY", "("}:
        out.pop()
    return " ".join(out).rstrip(" (,") or title.upper()[:limit]


def parse_script_md_strict(
    script_path: Path,
    facts: FactGraph,
    channel: ChannelProfile,
    run_id: str,
    existing: Storyboard | None = None,
) -> tuple[Storyboard, list[str]]:
    """Strictly parse 03_script.md (stripping HTML comments & outer fences) with line-level diagnostics."""
    raw = Path(script_path).read_text(encoding="utf-8")
    cleaned = strip_script_wrappers(raw)
    parse_errors: list[str] = []

    if not cleaned:
        raise ValueError(
            f"{script_path} contains no script content yet (only stub comments). "
            "Paste the generated script below <!-- PASTE_SCRIPT_BELOW --> and re-run --from validate-script."
        )

    existing_by_id = {b.id: b for b in existing.beats} if existing else {}
    lead_ms = channel.audio.cue_lead_ms
    title = existing.title if existing else facts.topic
    parsed_beats: list[Beat] = []

    current_meta: dict | None = None
    narration_lines: list[str] = []
    cues: list[CueSpec] = []
    seen_ids: set[str] = set()

    def _flush() -> None:
        nonlocal current_meta, narration_lines, cues
        if current_meta is None:
            return
        bid = current_meta["id"]
        line_no = current_meta["line_no"]
        if bid in seen_ids:
            parse_errors.append(f"Line {line_no} ({bid}): Duplicate beat ID '{bid}' — every beat must have a unique ID.")
        seen_ids.add(bid)
        base = existing_by_id.get(bid)
        narration = " ".join(ln.strip() for ln in narration_lines if ln.strip()).strip()
        if not narration:
            parse_errors.append(f"Line {line_no} ({bid}): Beat has empty spoken narration.")

        shot_raw = (current_meta.get("shot") or "").lower()
        try:
            shot_type = ShotType(shot_raw) if shot_raw else (base.shot_type if base else ShotType.DATA_CHART)
        except ValueError:
            shot_type = ShotType.DATA_CHART

        comp_raw = current_meta.get("component") or ""
        try:
            comp = VisualComponentType(comp_raw) if comp_raw else _SHOT_TO_COMPONENT[shot_type]
        except ValueError:
            comp = base.visual_component if base else _SHOT_TO_COMPONENT[shot_type]

        payload = dict(base.data_payload) if base else {}
        if current_meta.get("custom_component"):
            payload["custom_component"] = current_meta["custom_component"]
            if current_meta.get("scene_brief"):
                payload["scene_brief"] = current_meta["scene_brief"]
            comp = VisualComponentType.CUSTOM_SCENE
        if current_meta.get("asset_file"):
            payload["asset_file"] = current_meta["asset_file"]
        else:
            payload.pop("asset_file", None)
            payload.pop("asset_kind", None)
        if current_meta.get("recap"):
            payload["recap_beats"] = [
                r.strip() for r in current_meta["recap"].split(",") if r.strip()
            ]
        else:
            payload.pop("recap_beats", None)
            payload.pop("recap_chips", None)
        if current_meta.get("highlight_band"):
            parts = [p.strip() for p in current_meta["highlight_band"].split(",", 2)]
            try:
                y_pct = float(parts[0])
                h_pct = float(parts[1]) if len(parts) > 1 else 24.0
                hb_label = parts[2] if len(parts) > 2 else ""
                payload["highlight_band"] = {"yPct": y_pct, "hPct": h_pct, "label": hb_label, "tone": "warning"}
            except ValueError:
                pass
        else:
            payload.pop("highlight_band", None)

        src_name = current_meta.get("source") or (base.source_name if base else "")
        src_url = current_meta.get("source_url") or (base.source_url if base else "")
        dataset_date = current_meta.get("dataset_or_date") or (base.dataset_or_date if base else "")
        if not src_name:
            parse_errors.append(f"Line {line_no} ({bid}): Missing required 'Source:' provenance line.")

        act_raw = (current_meta.get("act") or "act2").lower()
        act = act_raw if act_raw in {"hook", "act1", "act2", "act3", "payoff"} else "act2"

        dedup_cues: list[CueSpec] = []
        seen_cue_keys: set[tuple[int, str]] = set()
        raw_cues = cues if cues else (base.cues if base else [])
        for c in raw_cues:
            ckey = (c.stage, c.trigger_phrase.strip().lower())
            if ckey not in seen_cue_keys:
                seen_cue_keys.add(ckey)
                dedup_cues.append(c.model_copy(deep=True))

        beat = Beat(
            id=bid,
            act=act,  # type: ignore[arg-type]
            chapter_label=current_meta.get("chapter") or (base.chapter_label if base else "Chapter 1"),
            shot_type=shot_type,
            narration=narration,
            visual_component=comp,
            headline=current_meta.get("headline") or (base.headline if base else bid),
            sublabel=current_meta.get("sublabel") or (base.sublabel if base else ""),
            source_line=f"Source: {src_name}" if src_name else "",
            source_name=src_name,
            source_url=src_url,
            dataset_or_date=dataset_date,
            visual_direction=current_meta.get("visual_direction") or (base.visual_direction if base else ""),
            data_ref=current_meta.get("data_ref", ""),
            voice=current_meta.get("voice", ""),
            visual=current_meta.get("visual", "").strip().lower(),
            target_seconds=float(current_meta.get("duration", 6.0)),
            data_payload=payload,
            cues=dedup_cues,
            pause_after_ms=max(120, min(800, int(current_meta.get("pause", 300)))),
        )
        parsed_beats.append(beat)
        current_meta = None
        narration_lines = []
        cues = []

    for line_no, raw_line in enumerate(cleaned.splitlines(), start=1):
        line = raw_line.strip()
        if line.startswith("# ") and current_meta is None:
            title = line[2:].strip() or title
            continue

        m_beat = _BEAT_HEADER_RE.match(line)
        if m_beat:
            _flush()
            kvs = {m.group("k").lower(): m.group("v") for m in _KV_RE.finditer(m_beat.group("rest"))}
            pause_str = kvs.get("pause", "300ms").lower().rstrip("ms")
            dur_str = kvs.get("duration", "6s").lower().rstrip("s")
            current_meta = {
                "id": m_beat.group("id"),
                "line_no": line_no,
                "shot": kvs.get("shot", ""),
                "component": kvs.get("component", ""),
                "act": kvs.get("act", "act2"),
                "pause": int(pause_str) if pause_str.isdigit() else 300,
                "duration": float(dur_str) if re.fullmatch(r"\d+(?:\.\d+)?", dur_str) else 6.0,
            }
            continue

        if current_meta is None:
            continue

        for prefix, key in (
            ("Chapter:", "chapter"),
            ("Headline:", "headline"),
            ("Sublabel:", "sublabel"),
            ("Source:", "source"),
            ("SourceURL:", "source_url"),
            ("DatasetOrDate:", "dataset_or_date"),
            ("VisualDirection:", "visual_direction"),
            ("Data:", "data_ref"),
            ("Voice:", "voice"),
            ("Visual:", "visual"),
            ("CustomComponent:", "custom_component"),
            ("SceneBrief:", "scene_brief"),
            ("AssetFile:", "asset_file"),
            ("Recap:", "recap"),
            ("HighlightBand:", "highlight_band"),
        ):
            if line.startswith(prefix):
                current_meta[key] = line.split(":", 1)[1].strip()
                break
        else:
            m_cue = _CUE_LINE_RE.match(line)
            if m_cue:
                sfx_raw = m_cue.group("sfx")
                sfx_val = None  # no sound unless the script asks for one
                if sfx_raw:
                    sfx_key = sfx_raw.lower()
                    if sfx_key in _SFX_ALIASES:
                        sfx_val = _SFX_ALIASES[sfx_key]
                    else:
                        try:
                            sfx_val = SfxCue(sfx_key)
                        except ValueError:
                            sfx_val = None
                cues.append(
                    CueSpec(
                        id=f"{current_meta['id']}_c{m_cue.group('stage')}",
                        stage=int(m_cue.group("stage")),
                        trigger_phrase=m_cue.group("phrase").strip(),
                        lead_ms=lead_ms,
                        action=m_cue.group("action").strip(),
                        sfx_cue=sfx_val,
                    )
                )
            elif line:
                narration_lines.append(line)

    _flush()

    if not parsed_beats:
        raise ValueError(
            f"No '## Beat: ...' blocks found in {script_path}. "
            "Follow the format in 02_script_prompt.md and re-run --from validate-script."
        )

    # Enforce strict per-beat cue isolation so foreign cues can never leak across beats
    parsed_beats = [
        b.model_copy(update={"cues": _isolate_beat_cues(b, parsed_beats)})
        for b in parsed_beats
    ]

    primary = facts.series[0] if facts.series else None
    vn = facts.verified_numbers
    thumb = existing.thumbnail_spec if existing else ThumbnailSpec(
        headline=_short_headline(title),
        stat_badge=str(vn.get("primary_pct", "")),
        subtext="",
        source_line=f"Source: {primary.source_name}" if primary else "",
        chart_labels=primary.labels if primary else [],
        chart_values=primary.values if primary else [],
        start_label=f"{vn.get('start_year', '')}: {primary.values[0]:.0f}" if primary else "",
        end_label=f"{vn.get('end_year', '')}: {primary.values[-1]:.1f}" if primary else "",
        semantic_tone="danger",
    )

    sb = Storyboard(
        run_id=run_id,
        title=title,
        topic=facts.topic,
        channel_profile=channel,
        writer_model_used=existing.writer_model_used if existing else "",
        chapter_outline=existing.chapter_outline if existing else [],
        thumbnail_concepts=existing.thumbnail_concepts if existing else [],
        fps=30,
        thumbnail_spec=thumb,
        beats=parsed_beats,
    )
    return sb, parse_errors


def apply_script_md(storyboard: Storyboard, script_path: Path) -> Storyboard:
    """Backward-compatible helper merging edits from 03_script.md into an existing Storyboard."""
    dummy_facts = FactGraph(topic=storyboard.topic, hook_thesis=storyboard.title, facts=[])
    merged, _ = parse_script_md_strict(
        script_path=script_path,
        facts=dummy_facts,
        channel=storyboard.channel_profile,
        run_id=storyboard.run_id,
        existing=storyboard,
    )
    return merged
