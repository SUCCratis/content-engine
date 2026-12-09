"""Hard Pre-TTS, Spoken-Number, Homophone, AI-Filler, and Per-Claim Provenance Linter."""

from __future__ import annotations

import re
from typing import Any

from engine.models import FactGraph, Storyboard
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


def lint_storyboard_hard(
    storyboard: Storyboard,
    facts: FactGraph | None = None,
    fail_fast: bool = True,
    check_provenance: bool = True,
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

    # 2. Per-claim provenance check
    if check_provenance:
        errors.extend(validate_provenance(storyboard, facts))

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

    # 5. Channel art direction & FactGraph-grounded thumbnail concepts
    errors.extend(validate_visual_directions(storyboard))
    if storyboard.thumbnail_concepts:
        errors.extend(
            validate_thumbnail_concepts(
                storyboard.thumbnail_concepts,
                facts=facts,
                channel=storyboard.channel_profile,
            )
        )

    if fail_fast and errors:
        raise HardLintError(errors)
    return errors
