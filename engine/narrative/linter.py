"""Hard Pre-TTS, Spoken-Number, Homophone, AI-Filler, and Per-Claim Provenance Linter."""

from __future__ import annotations

import json
import re
from typing import Any

from engine.models import FactGraph, ShotType, Storyboard, VisualComponentType
from engine.narrative.data_inventory import MAX_USES_PER_SERIES, build_data_inventory, check_beat_ref
from engine.narrative.asset_briefs import (
    validate_thumbnail_concepts,
    validate_visual_directions,
)


class HardLintError(RuntimeError):
    """Raised when a storyboard violates non-negotiable spoken, provenance, or visual invariants."""

    def __init__(self, errors: list[str]) -> None:
        self.errors = errors
        joined = "\n  - ".join(errors)
        super().__init__(f"Hard pre-TTS/provenance lint failed with {len(errors)} error(s):\n  - {joined}")


_ALLOWED_COMPACT_SUFFIX = re.compile(
    r"^\d+(?:st|nd|rd|th|s|x|k|m|b|t|mo|yr|yrs|px|ms|fps|gw|mw|kw|twh|mwh)$",
    re.IGNORECASE,
)

_PLACEHOLDER_PATTERNS = [
    re.compile(r"\bxx\b", re.IGNORECASE),
    re.compile(r"\bCALCULATING\b", re.IGNORECASE),
    re.compile(r"\bAWAITING\b", re.IGNORECASE),
    re.compile(r"\bTODO\b", re.IGNORECASE),
    re.compile(r"\bTBD\b", re.IGNORECASE),
    re.compile(r"\bPLACEHOLDER\b", re.IGNORECASE),
    re.compile(r"\bLOREM\b", re.IGNORECASE),
]

_INCREASE_PLUS_PATTERN = re.compile(
    r"\b(jump|jumped|surge|surged|rise|rose|increase|increased|climb|climbed|gain|gained|up)\s+(of\s+|by\s+)?plus\b",
    re.IGNORECASE,
)

# Bare single-digit counts before words that create TTS homophone traps ("4 ultrasonic" -> "for ultrasonic", "2 states" -> "to states")
_HOMOPHONE_DIGIT_PATTERN = re.compile(
    r"(?<!\$)(?<!\.)\b([24])\s+([a-zA-Z]{3,})\b"
)

_BANNED_SPOKEN_AI_FILLER = (
    "household ledgers",
    "macroeconomic baselines",
    "shifted dramatically upward",
    "sharp shock",
    "stark trajectory",
    "cost structure fractured",
    "tracked predictable",
    "unprecedented level",
    "unprecedented pace",
    "unprecedented rate",
    "welcome back",
    "let's dive in",
    "nobody talks about",
)

_BASE_PERIOD_EQ_PATTERN = re.compile(r"\b(?:19|20)\d{2}-\d{2}\s*=\s*\d+")
_BASE_PERIOD_RANGE_PATTERN = re.compile(r"\b(?:19\d{2}-\d{2})\b")
_SUBTITLE_ONLY_KEYS = {"axis_subtitle", "sublabel", "source_line", "subtext"}

_NON_BLS_PART_TERMS = (
    "bumper",
    "ultrasonic",
    "radar",
    "calibration",
    "recalibration",
    "state farm",
    "allstate",
    "progressive",
    "geico",
    "underwriting loss",
    "combined ratio",
)


# "54.0 percent" is read aloud as "fifty-four point zero"; spoken figures drop a trailing .0
_TRAILING_ZERO_DECIMAL = re.compile(r"(?<![\d.])(\d[\d,]*)\.0+(?![\d])")


def _find_missing_space_tokens(text: str) -> list[str]:
    bad: list[str] = []
    for match in re.finditer(r"\b\d+[A-Za-z]{2,}\b", text):
        token = match.group(0)
        if not _ALLOWED_COMPACT_SUFFIX.match(token):
            bad.append(token)
    return bad


def _walk_strings(obj: Any, path: str = "") -> list[tuple[str, str]]:
    found: list[tuple[str, str]] = []
    if isinstance(obj, str):
        found.append((path, obj))
    elif isinstance(obj, dict):
        for k, v in obj.items():
            sub = f"{path}.{k}" if path else str(k)
            found.extend(_walk_strings(v, sub))
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            found.extend(_walk_strings(v, f"{path}[{i}]"))
    return found


def sanitize_spoken_numbers(text: str) -> str:
    """Fix common TTS homophone traps (e.g., bare '4 ultrasonic' -> 'four ultrasonic', '2 states' -> 'two states')."""
    word_map = {"2": "two", "4": "four"}

    def _repl(match: re.Match[str]) -> str:
        digit, nxt = match.group(1), match.group(2)
        if nxt.lower() in {"percent", "million", "billion", "trillion", "thousand"}:
            return match.group(0)
        return f"{word_map[digit]} {nxt}"

    return _HOMOPHONE_DIGIT_PATTERN.sub(_repl, text)


def validate_evidence_quotes(facts: FactGraph | None) -> list[str]:
    """Enforce verbatim evidence_quote presence on live_grounded dossiers so manual edits cannot bypass Stage 1."""
    if facts is None or facts.research_mode != "live_grounded":
        return []
    errors: list[str] = []
    for fact in facts.facts:
        if fact.verified_by_code:
            continue
        if not (fact.evidence_quote or "").strip():
            errors.append(
                f"[dossier:{fact.id}] Non-code-verified FactItem is missing `evidence_quote` "
                f"(source: {fact.source_url or fact.source_name}). Run verify_dossier_evidence or add a verified verbatim quote."
            )
    for mech in facts.mechanisms:
        if not (mech.evidence_quote or "").strip():
            errors.append(
                f"[dossier:{mech.id}] MechanismNode '{mech.title}' is missing `evidence_quote` "
                f"(source: {mech.source_url or mech.source_name}). Run verify_dossier_evidence or add a verified verbatim quote."
            )
    return errors


def validate_provenance(storyboard: Storyboard, facts: FactGraph | None) -> list[str]:
    """Enforce per-claim provenance and block false global BLS attribution on non-BLS claims."""
    errors: list[str] = []
    known_sources: set[str] = set()
    if facts:
        for s in facts.series:
            if s.source_name:
                known_sources.add(s.source_name.lower())
        for cs in facts.cited_sources:
            if cs.publisher:
                known_sources.add(cs.publisher.lower())
            if cs.title:
                known_sources.add(cs.title.lower())
        for m in facts.mechanisms:
            if m.source_name:
                known_sources.add(m.source_name.lower())
        for f in facts.facts:
            if f.source_name:
                known_sources.add(f.source_name.lower())

    for beat in storyboard.beats:
        src = (beat.source_name or beat.source_line or "").strip()
        src_low = src.lower()
        narr_low = f"{beat.headline} {beat.narration}".lower()

        if not src:
            errors.append(f"[{beat.id}] Missing per-beat provenance (source_name / Source:).")
            continue

        # Block false BLS attribution on itemized part/company claims that BLS never publishes
        cites_only_bls = ("bureau of labor statistics" in src_low or "bls" in src_low) and not any(
            k in src_low for k in ("aaa", "ccc", "iihs", "j.d. power", "naic", "s&p", "am best", "state farm", "allstate", "progressive", "sec", "reuters", "wsj", "ap", "insurance")
        )
        if cites_only_bls and any(term in narr_low for term in _NON_BLS_PART_TERMS):
            errors.append(
                f"[{beat.id}] False BLS attribution: beat discusses itemized parts/company results "
                f"but cites only '{src}'."
            )

        if facts and facts.research_mode == "live_grounded" and known_sources:
            src_clean = re.sub(r"^source:\s*", "", src_low).strip()
            matched = any(
                (src_clean in ks or ks in src_clean or any(tok in ks for tok in re.findall(r"[a-z]{4,}", src_clean)))
                for ks in known_sources
            )
            if not matched:
                errors.append(
                    f"[{beat.id}] Beat source '{src}' is not grounded in 01_dossier.json."
                )

    return errors


_NUM_TOKEN_RE = re.compile(r"\d[\d,]*(?:\.\d+)?")


def _as_float(tok: str) -> float | None:
    try:
        return float(tok.replace(",", ""))
    except ValueError:
        return None


def _source_tokens(text: str) -> set[str]:
    return {t for t in re.findall(r"[a-z]{3,}", text.lower()) if t not in {"the", "and", "data", "for"}}


_DATA_COMPONENTS = {
    VisualComponentType.MULTI_SERIES_CHART,
    VisualComponentType.RANKED_BAR_BREAKDOWN,
    VisualComponentType.STAT_CALLOUT,
}
_FINGERPRINT_KEYS = (
    "labels", "values", "secondary_values", "threshold_index", "reveal_through_index",
    "start_drawn_index", "items", "hero_stat",
)


def validate_data_bindings(storyboard: Storyboard, facts: FactGraph, bound: bool = False) -> list[str]:
    """Every chart/stat beat shows its own dossier data, once, with its own source.

    Script-level checks (any time): a valid `Data:` ref per data beat, usage budget, stat spoken in
    narration, matching source. With `bound=True` (after binding) also: no beat lost its data, and
    no two data beats render identical numbers.
    """
    errors: list[str] = []
    inv = build_data_inventory(facts)
    uses: dict[str, list[str]] = {}
    keys: dict[str, str] = {}

    for beat in storyboard.beats:
        if bound and beat.data_payload.get("unbound_data_reason"):
            errors.append(
                f"[{beat.id}] Data beat had no usable data ({beat.data_payload['unbound_data_reason']}) "
                "and was turned into a clipping — fix its `Data:` line or make it a clipping on purpose."
            )
        if beat.shot_type not in (ShotType.DATA_CHART, ShotType.STAT_CALLOUT):
            continue
        ref, items, err = check_beat_ref(beat.shot_type, beat.data_ref, inv)
        if err:
            errors.append(f"[{beat.id}] `Data:` {err}.")
            continue
        if ref.key in keys:
            errors.append(f"[{beat.id}] Shows the same data as {keys[ref.key]} ('{ref.key}').")
        keys.setdefault(ref.key, beat.id)
        for r in ref.refs:
            uses.setdefault(r, []).append(beat.id)
        if ref.kind == "stat":
            said = {v for v in (_as_float(t) for t in _NUM_TOKEN_RE.findall(beat.narration)) if v is not None}
            need = [n for n in items[0].numbers if _as_float(n) is not None]
            if need and not any(_as_float(n) in said for n in need):
                errors.append(
                    f"[{beat.id}] Stat card shows {items[0].display} but the narration never says it "
                    "(say the figure in digits)."
                )
        item_src = " ".join(it.source_name for it in items)
        if beat.source_name and item_src and not (_source_tokens(beat.source_name) & _source_tokens(item_src)):
            errors.append(
                f"[{beat.id}] Source '{beat.source_name}' does not match the data's source '{items[0].source_name}'."
            )

    for r, beat_ids in uses.items():
        cap = MAX_USES_PER_SERIES if r.startswith("line:") else 1
        if len(beat_ids) > cap:
            errors.append(f"'{r}' is used by {len(beat_ids)} beats ({', '.join(beat_ids)}); the limit is {cap}.")

    if bound:
        seen: dict[str, str] = {}
        for beat in storyboard.beats:
            if beat.visual_component not in _DATA_COMPONENTS:
                continue
            fp = json.dumps(
                [beat.visual_component.value, {k: beat.data_payload.get(k) for k in _FINGERPRINT_KEYS}],
                sort_keys=True,
                default=str,
            )
            if fp in seen:
                errors.append(f"[{beat.id}] Renders the same numbers as {seen[fp]} (duplicate chart/stat).")
            seen.setdefault(fp, beat.id)
    return errors


SHOT_MIX_MIN_BEATS = 12  # shorter scripts (single chapters, demos) are too small to judge
STAT_CLUSTER_WINDOW = 5
STAT_CLUSTER_MIN_COUNT = 3
TITLE_THUMB_MAX_WORD_OVERLAP = 0.60

_TITLE_THUMB_STOPWORDS = frozenset({
    "the", "and", "for", "with", "from", "into", "over", "out", "off", "all",
    "why", "how", "what", "who", "when", "where", "your", "you", "our", "its",
    "this", "that", "these", "those", "not", "but", "are", "was", "were",
    "has", "have", "had", "been", "will", "can", "did", "does", "just",
    "even", "still", "ever", "never", "too", "very", "more", "most", "really",
    "won", "don", "isn", "aren", "wasn", "weren", "youre", "theyre", "cant",
})


def _parse_grammar_floor(spec: str) -> int:
    """Parse lower bound from a visual_grammar range string like '2-4' or '3'."""
    m = re.search(r"(\d+)", spec or "")
    return int(m.group(1)) if m else 0


def _extract_numeric_figures(text: str) -> set[float]:
    """Extract normalized numeric figures (excluding bare punctuation/signs) for duplication checks."""
    nums: set[float] = set()
    for m in re.finditer(r"[+-]?\$?\s*(\d{1,3}(?:,\d{3})+|\d+(?:\.\d+)?)\s*%?", text or ""):
        val = _as_float(m.group(1))
        if val is not None:
            nums.add(abs(val))
    return nums


def _extract_content_words(text: str) -> set[str]:
    cleaned = re.sub(r"['’]s\b", "", (text or "").lower())
    cleaned = re.sub(r"['’](?:re|ve|ll|d|t|m)\b", "", cleaned)
    return {
        tok
        for tok in re.findall(r"[a-z]{3,}", cleaned)
        if tok not in _TITLE_THUMB_STOPWORDS
    }


def validate_title_thumbnail_duplication(storyboard: Storyboard) -> list[str]:
    """Fail if episode title and any thumbnail_concepts[].text_overlay repeat a figure or >60% content words."""
    errors: list[str] = []
    title = (storyboard.title or "").strip()
    if not title or not storyboard.thumbnail_concepts:
        return errors

    title_nums = _extract_numeric_figures(title)
    title_words = _extract_content_words(title)

    for idx, tc in enumerate(storyboard.thumbnail_concepts, start=1):
        overlay = (tc.text_overlay or "").strip()
        if not overlay:
            continue
        overlay_nums = _extract_numeric_figures(overlay)
        shared_nums = sorted(title_nums & overlay_nums)
        if shared_nums:
            formatted = ", ".join(f"{n:g}" for n in shared_nums)
            errors.append(
                f"[thumbnail_concept_{idx}] Title ('{title}') and text_overlay ('{overlay}') "
                f"repeat the same numeric figure ({formatted}) — keep the figure in one place to preserve the curiosity gap."
            )
        overlay_words = _extract_content_words(overlay)
        if overlay_words and title_words:
            shared_words = sorted(overlay_words & title_words)
            overlap_ratio = len(shared_words) / len(overlay_words)
            if overlap_ratio > TITLE_THUMB_MAX_WORD_OVERLAP + 1e-9:
                errors.append(
                    f"[thumbnail_concept_{idx}] High title/thumbnail content-word overlap "
                    f"({overlap_ratio:.0%} > {TITLE_THUMB_MAX_WORD_OVERLAP:.0%}, shared={shared_words}) "
                    f"between title ('{title}') and text_overlay ('{overlay}')."
                )
    return errors


def validate_shot_mix(storyboard: Storyboard) -> list[str]:
    """Channel visual grammar & YPP guards: shot share, clipping cap, stat anti-clustering, and custom scene floor."""
    errors: list[str] = []
    beats = storyboard.beats
    active_beats = [b for b in beats if (b.visual or "").strip().lower() != "hold"]
    grammar = storyboard.channel_profile.visual_grammar

    # 1. Strict editorial_clipping cap (active visual cards only; hold beats show no new card)
    clipping_beats = [b for b in active_beats if b.shot_type == ShotType.EDITORIAL_CLIPPING]
    if grammar.max_editorial_clippings > 0 and len(clipping_beats) > grammar.max_editorial_clippings:
        errors.append(
            f"[shot_mix] {len(clipping_beats)} active `editorial_clipping` beats exceed the "
            f"cap of {grammar.max_editorial_clippings} per episode (YPP anti-slideshow guard). "
            "Convert excess clippings into original charts, illustrations, or custom scenes."
        )

    # 2. Stat callout anti-clustering: no >= 3 stat cards inside any 5-beat sliding window
    if len(active_beats) >= STAT_CLUSTER_WINDOW:
        reported_cluster_ids: set[tuple[str, ...]] = set()
        for i in range(len(active_beats) - STAT_CLUSTER_WINDOW + 1):
            window = active_beats[i : i + STAT_CLUSTER_WINDOW]
            stat_ids = tuple(b.id for b in window if b.shot_type == ShotType.STAT_CALLOUT)
            if len(stat_ids) >= STAT_CLUSTER_MIN_COUNT and stat_ids not in reported_cluster_ids:
                reported_cluster_ids.add(stat_ids)
                errors.append(
                    f"[shot_mix] `stat_callout` cluster detected: {len(stat_ids)} stat cards "
                    f"({', '.join(stat_ids)}) inside a {STAT_CLUSTER_WINDOW}-beat window "
                    f"({window[0].id}..{window[-1].id}). Consolidate into a progressive chart or break up with visual beats."
                )

    # 3. Full-episode grammar checks (shot share + custom_scenes_per_episode floor)
    if len(beats) >= SHOT_MIX_MIN_BEATS:
        counts: dict[str, int] = {}
        for b in beats:
            kind = (
                "custom_scene"
                if str(b.data_payload.get("custom_component", "")).strip()
                else b.shot_type.value
            )
            counts[kind] = counts.get(kind, 0) + 1
        for shot, n in sorted(counts.items()):
            if n / len(beats) > grammar.max_shot_share + 1e-9:
                errors.append(
                    f"[shot_mix] {n} of {len(beats)} beats are `{shot}` ({n / len(beats):.0%}); the channel allows "
                    f"{grammar.max_shot_share:.0%}. Turn some into other shot types (custom scenes, illustrations, charts)."
                )

        min_custom = _parse_grammar_floor(grammar.custom_scenes_per_episode)
        distinct_custom = {
            str(b.data_payload.get("custom_component", "")).strip()
            for b in beats
            if str(b.data_payload.get("custom_component", "")).strip()
        }
        if min_custom > 0 and len(distinct_custom) < min_custom:
            errors.append(
                f"[shot_mix] Only {len(distinct_custom)} distinct `custom_scene` component(s) planned; "
                f"channel visual_grammar.custom_scenes_per_episode ('{grammar.custom_scenes_per_episode}') "
                f"requires at least {min_custom}."
            )

    # 4. Each named CustomScene component appears at most once
    seen: dict[str, str] = {}
    for b in beats:
        name = str(b.data_payload.get("custom_component", "")).strip()
        if not name:
            continue
        if name in seen:
            errors.append(f"[{b.id}] Custom scene '{name}' is already used by {seen[name]}; each scene appears once.")
        seen.setdefault(name, b.id)
    return errors


def lint_storyboard_hard(
    storyboard: Storyboard,
    facts: FactGraph | None = None,
    fail_fast: bool = True,
    check_provenance: bool = True,
    check_data: bool = False,
    data_bound: bool = False,
) -> list[str]:
    """Run hard deterministic QA checks on narration, spoken numbers, provenance, and display strings."""
    errors: list[str] = []

    if not storyboard.beats:
        errors.append("Storyboard has zero beats.")

    # 1. Spoken TTS narration hygiene + homophone & AI-filler guards
    for beat in storyboard.beats:
        text = beat.narration
        low = text.lower()
        if "=" in text:
            errors.append(f"[{beat.id}] Narration contains '=' symbol: '{text[:90]}'")
        if "(" in text or ")" in text:
            errors.append(f"[{beat.id}] Narration contains parenthetical metadata: '{text[:90]}'")
        if _BASE_PERIOD_RANGE_PATTERN.search(text):
            errors.append(f"[{beat.id}] Narration contains raw base-period range (e.g. 1982-84).")
        if _INCREASE_PLUS_PATTERN.search(text):
            errors.append(f"[{beat.id}] Narration says 'plus' after an increase verb.")
        bad_concat = _find_missing_space_tokens(text)
        if bad_concat:
            errors.append(f"[{beat.id}] Narration has missing value-unit space: {bad_concat}")
        for m in _TRAILING_ZERO_DECIMAL.finditer(text):
            errors.append(
                f"[{beat.id}] Narration says '{m.group(0)}' — the voice reads it as 'point zero'; write '{m.group(1)}'."
            )

        # Homophone check (e.g., '4 ultrasonic' -> TTS blurs '4' with 'for')
        for m in _HOMOPHONE_DIGIT_PATTERN.finditer(text):
            if m.group(2).lower() not in {"percent", "million", "billion", "trillion", "thousand"}:
                errors.append(
                    f"[{beat.id}] Spoken homophone trap '{m.group(0)}' — spell out '{m.group(1)}' as a word."
                )

        # Abstract AI filler check
        for filler in _BANNED_SPOKEN_AI_FILLER:
            if filler in low:
                errors.append(f"[{beat.id}] Abstract AI filler phrase detected: '{filler}'.")

    # 2. Per-claim provenance & grounded dossier evidence_quote check
    if check_provenance:
        errors.extend(validate_provenance(storyboard, facts))
        errors.extend(validate_evidence_quotes(facts))

    # 3. Display string & payload hygiene
    for beat in storyboard.beats:
        fields = [
            (f"{beat.id}.headline", beat.headline),
            (f"{beat.id}.sublabel", beat.sublabel),
            (f"{beat.id}.source_line", beat.source_line),
        ] + _walk_strings(beat.data_payload, f"{beat.id}.data_payload")

        for field_path, val in fields:
            key_leaf = field_path.split(".")[-1]
            if "))" in val or "((" in val:
                errors.append(f"[{field_path}] Broken double parentheses in '{val}'.")
            bad_concat = _find_missing_space_tokens(val)
            if bad_concat:
                errors.append(f"[{field_path}] Missing space between value and unit: {bad_concat} in '{val}'.")
            for pat in _PLACEHOLDER_PATTERNS:
                if pat.search(val):
                    errors.append(f"[{field_path}] Disallowed placeholder/hardcoded token in '{val}'.")
            if key_leaf not in _SUBTITLE_ONLY_KEYS and _BASE_PERIOD_EQ_PATTERN.search(val):
                errors.append(
                    f"[{field_path}] Raw base-period equation leaked outside axis_subtitle: '{val}'."
                )

    # 4. Thumbnail anti-duplication & readability
    thumb = storyboard.thumbnail_spec
    for t_field, t_val in [
        ("thumbnail.headline", thumb.headline),
        ("thumbnail.stat_badge", thumb.stat_badge),
        ("thumbnail.subtext", thumb.subtext),
        ("thumbnail.start_label", thumb.start_label),
        ("thumbnail.end_label", thumb.end_label),
    ]:
        bad_concat = _find_missing_space_tokens(t_val)
        if bad_concat:
            errors.append(f"[{t_field}] Missing value-unit space: {bad_concat} in '{t_val}'.")
        if _BASE_PERIOD_EQ_PATTERN.search(t_val):
            errors.append(f"[{t_field}] Raw base-period metadata leaked into thumbnail: '{t_val}'.")
        for pat in _PLACEHOLDER_PATTERNS:
            if pat.search(t_val):
                errors.append(f"[{t_field}] Placeholder token leaked into thumbnail: '{t_val}'.")

    badge_nums = {
        m.group(0).lstrip("+")
        for m in re.finditer(r"[+-]?\d+(?:\.\d+)?%?", thumb.stat_badge)
        if len(m.group(0).lstrip("+")) >= 2
    }
    other_text = f"{thumb.headline} {thumb.subtext}"
    for num in badge_nums:
        clean_num = num.rstrip("%")
        if re.search(rf"\b{re.escape(clean_num)}\b", other_text):
            errors.append(
                f"[thumbnail] Stat '{num}' repeated in both stat_badge ('{thumb.stat_badge}') "
                f"and headline/subtext ('{other_text}')."
            )

    if len(thumb.start_label) > 20:
        errors.append(f"[thumbnail.start_label] Too verbose for mobile (>20 chars): '{thumb.start_label}'.")
    if len(thumb.end_label) > 20:
        errors.append(f"[thumbnail.end_label] Too verbose for mobile (>20 chars): '{thumb.end_label}'.")

    # 5. Channel art direction, FactGraph-grounded thumbnail concepts, & title/thumbnail non-duplication
    errors.extend(validate_visual_directions(storyboard))
    if storyboard.thumbnail_concepts:
        errors.extend(
            validate_thumbnail_concepts(
                storyboard.thumbnail_concepts,
                facts=facts,
                channel=storyboard.channel_profile,
            )
        )
        errors.extend(validate_title_thumbnail_duplication(storyboard))

    # 6. YPP & channel visual grammar shot-mix checks (always fail-fast before any paid critic call)
    errors.extend(validate_shot_mix(storyboard))

    # 7. Data beats: own ref, budget, spoken stat, matching source, no duplicate renders
    if check_data and facts is not None:
        errors.extend(validate_data_bindings(storyboard, facts, bound=data_bound))

    if fail_fast and errors:
        raise HardLintError(errors)
    return errors
