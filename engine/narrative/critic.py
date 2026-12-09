"""Tightened Anti-AI Rhetoric Critic, Mechanism Depth Auditor, and FactGraph Lock."""

from __future__ import annotations

import re
import statistics

from pydantic import BaseModel

from engine.llm.base import LLMProvider
from engine.models import (
    Beat,
    CriticReport,
    FactGraph,
    Storyboard,
    VisualComponentType,
)
from engine.narrative.linter import lint_storyboard_hard, sanitize_spoken_numbers

_BANNED_CLICHES = (
    "welcome back",
    "hey guys",
    "in this video",
    "let's dive in",
    "nobody talks about",
    "here is the gap",
    "the real shock isn't",
    "today we are going to",
    "don't forget to subscribe",
    "tracked predictable",
    "macroeconomic baselines",
    "cost structure fractured",
    "reveals a stark trajectory",
    "stark trajectory",
    "unprecedented level",
    "unprecedented rate",
    "mere inflation",
)

_THROAT_CLEARING_REGEXES = [
    re.compile(r"\bexamining the\b.+?\bdata reveals\b", re.IGNORECASE),
    re.compile(r"\blooking at the\b.+?\bdata shows\b", re.IGNORECASE),
]

_ANTITHESIS_PATTERNS: list[tuple[str, str]] = [
    ("everyone_blames", r"\beveryone blames\b.+?\bbut\b"),
    ("not_x_but_y", r"\bnot\s+[^.,;]{2,35},?\s+but\b"),
    ("isnt_x_its_y", r"\b(isn['’]t|wasn['’]t)\s+[^.,;]{2,35}[—–-]+\s*it['’]s\b"),
    ("back_in_by", r"\bback in\s+\d{4}\b.+?\bby\s+\d{4}\b"),
]

_FALLBACK_ROTATION = [
    VisualComponentType.SPLIT_LEDGER_COMPARISON,
    VisualComponentType.MULTI_SERIES_CHART,
    VisualComponentType.RANKED_BAR_BREAKDOWN,
    VisualComponentType.EDITORIAL_HOOK,
]


class _LLMCriticRewrite(BaseModel):
    rewritten_narration: str


def _sentence_lengths(beats: list[Beat]) -> list[int]:
    lengths: list[int] = []
    for b in beats:
        sents = [s.strip() for s in re.split(r"[.!?]+", b.narration) if s.strip()]
        for s in sents:
            wc = len(re.findall(r"\S+", s))
            if wc > 0:
                lengths.append(wc)
    return lengths


def sanitize_spoken_narration(text: str) -> str:
    """Deterministically strip raw parenthetical metadata, 'jump of plus', and homophone traps."""
    cleaned = re.sub(r"\s*\([^)]*=[^)]*\)", "", text)
    cleaned = re.sub(r"\s*\([^)]*\)", "", cleaned)
    cleaned = re.sub(
        r"\b(jump|jumped|surge|surged|rise|rose|increase|increased|climb|climbed|gain|gained|up)\s+(of\s+|by\s+)?plus\s+",
        r"\1 \2",
        cleaned,
        flags=re.IGNORECASE,
    )
    cleaned = re.sub(r"(\d+(?:\.\d+)?)Index\b", r"\1 points", cleaned, flags=re.IGNORECASE)
    cleaned = sanitize_spoken_numbers(cleaned)
    cleaned = re.sub(r"\s{2,}", " ", cleaned).strip()
    return cleaned


def audit_and_repair_storyboard(
    storyboard: Storyboard,
    facts: FactGraph | None = None,
    llm: LLMProvider | None = None,
    hard_fail: bool = False,
) -> Storyboard:
    """Audit clichés, throat-clearing, antithesis loops, mechanism depth, FactGraph lock, and hard lint."""
    issues: list[str] = []
    repairs: list[str] = []
    antithesis_hits: list[str] = []
    fact_leaks: list[str] = []

    beats: list[Beat] = [b.model_copy(deep=True) for b in storyboard.beats]
    thumb = storyboard.thumbnail_spec.model_copy(deep=True)

    if not beats:
        return storyboard.model_copy(
            update={
                "critic_report": CriticReport(
                    passed=False,
                    score=0.0,
                    issues_found=["Storyboard contains zero beats."],
                )
            }
        )

    flagged_beat_indices: set[int] = set()

    # 0. Pre-sanitize spoken narration for raw parenthetical equations / 'jump of plus'
    for idx, b in enumerate(beats):
        sanitized = sanitize_spoken_narration(b.narration)
        if sanitized != b.narration:
            issues.append(f"Raw metadata/symbol phrase detected in narration of '{b.id}'.")
            b.narration = sanitized
            repairs.append(f"Sanitized spoken narration of '{b.id}' for clean TTS.")
            flagged_beat_indices.add(idx)

    # 1. Banned AI clichés & LLM throat-clearing across ALL beats
    for idx, b in enumerate(beats):
        lower = b.narration.lower()
        for cliche in _BANNED_CLICHES:
            if cliche in lower:
                issues.append(f"Banned AI cliché/filler '{cliche}' in beat '{b.id}'.")
                flagged_beat_indices.add(idx)
                cleaned = re.sub(
                    re.escape(cliche) + r"[,:!.\s-]*",
                    "",
                    b.narration,
                    flags=re.IGNORECASE,
                ).strip()
                if cleaned:
                    b.narration = cleaned[0].upper() + cleaned[1:]
                    repairs.append(f"Stripped cliché '{cliche}' from beat '{b.id}'.")
        for pat in _THROAT_CLEARING_REGEXES:
            if pat.search(b.narration):
                issues.append(f"Generic LLM throat-clearing detected in beat '{b.id}'.")
                flagged_beat_indices.add(idx)

    # 2. Structural repetitive antithesis syntax detection
    for idx, b in enumerate(beats):
        lower = b.narration.lower()
        for label, pat in _ANTITHESIS_PATTERNS:
            if re.search(pat, lower):
                antithesis_hits.append(f"{b.id}:{label}")
                flagged_beat_indices.add(idx)
    if len(antithesis_hits) >= 2:
        issues.append(
            f"Repetitive LLM antithesis syntax detected across {len(antithesis_hits)} beats: {antithesis_hits}"
        )

    # 3. Concrete mechanism depth check (ensure we don't just repeat headline % without causality)
    if facts and facts.causal_mechanisms and len(beats) >= 3:
        mech_keywords = {
            w.lower()
            for m in facts.causal_mechanisms
            for w in re.findall(r"[a-zA-Z]{5,}", m)
        }
        non_hook_text = " ".join(b.narration.lower() for b in beats[1:])
        mech_hits = sum(1 for kw in mech_keywords if kw in non_hook_text)
        if mech_keywords and mech_hits < 2:
            issues.append(
                "Thin causal depth: non-hook beats do not explain concrete mechanisms from dossier."
            )
            flagged_beat_indices.add(min(2, len(beats) - 1))

    # 4. Sentence-length variance check
    lengths = _sentence_lengths(beats)
    stdev = round(statistics.pstdev(lengths), 2) if len(lengths) >= 2 else 0.0
    if len(lengths) >= 4 and stdev < 2.5:
        issues.append(
            f"Monotone sentence cadence detected (sentence length stdev={stdev} < 2.5 words)."
        )
        flagged_beat_indices.add(0)

    # Optional LLM copy-edit rewrite pass when online and rhetoric/mechanism issues were flagged
    if llm is not None and llm.name != "demo" and flagged_beat_indices:
        mech_hint = "; ".join(facts.causal_mechanisms) if facts else ""
        for idx in sorted(flagged_beat_indices):
            b = beats[idx]
            must_keep = [c.trigger_phrase for c in b.cues]
            try:
                rewritten = llm.complete_json(
                    system_prompt=(
                        "You are an Economist/FT copy editor. Rewrite the narration to eliminate "
                        "generic LLM throat-clearing ('tracked predictable', 'stark trajectory', "
                        "'examining the data reveals'), clichés, parentheses, '=' signs, and 'jump of plus'. "
                        "Mix crisp 6-word sentences with concrete explanatory sentences."
                    ),
                    user_prompt=(
                        f"Original narration:\n{b.narration}\n\n"
                        f"Concrete mechanisms to ground if relevant: {mech_hint}\n"
                        f"You MUST include these exact cue trigger phrases verbatim: {must_keep}"
                    ),
                    schema=_LLMCriticRewrite,
                )
                candidate = sanitize_spoken_narration(rewritten.rewritten_narration.strip())
                if candidate and all(p.lower() in candidate.lower() for p in must_keep):
                    b.narration = candidate
                    repairs.append(f"LLM copy-edited beat '{b.id}' for concrete editorial cadence.")
            except Exception:
                pass

    # 5. Eliminate consecutive duplicate visual components
    for i in range(1, len(beats)):
        if beats[i].visual_component == beats[i - 1].visual_component:
            dup = beats[i].visual_component
            issues.append(
                f"Consecutive duplicate visual component '{dup.value}' on beat '{beats[i].id}'."
            )
            replacement = next(
                (
                    c
                    for c in _FALLBACK_ROTATION
                    if c != dup
                    and (i + 1 >= len(beats) or c != beats[i + 1].visual_component)
                ),
                VisualComponentType.SPLIT_LEDGER_COMPARISON,
            )
            beats[i].visual_component = replacement
            repairs.append(
                f"Swapped beat '{beats[i].id}' visual from {dup.value} to {replacement.value}."
            )

    # 6. FactGraph Numeric Lock & Thumbnail Anti-Duplication Audit
    if facts is not None:
        expected_pct = facts.verified_numbers.get("primary_pct", "")
        if expected_pct:
            expected_num_only = expected_pct.lstrip("+").rstrip("%")
            pct_nums = re.findall(r"[+-]?\d+(?:\.\d+)?%", f"{thumb.headline} {thumb.stat_badge}")
            for found_pct in pct_nums:
                clean_found = found_pct.lstrip("+").rstrip("%")
                if clean_found != expected_num_only and abs(float(clean_found) - float(expected_num_only)) > 0.6:
                    leak = f"Thumbnail stat '{found_pct}' contradicts FactGraph primary_pct '{expected_pct}'."
                    fact_leaks.append(leak)
                    issues.append(leak)
                    thumb.stat_badge = f"{expected_pct} SURGE"
                    thumb.headline = re.sub(r"[+-]?\d+(?:\.\d+)?%", "", thumb.headline).strip() or "THE COST SHIFT"
                    repairs.append(f"Locked thumbnail stat strictly to FactGraph ({expected_pct}).")

            # Prevent duplicate stat repetition between stat_badge and subtext/headline
            if expected_num_only and re.search(rf"\b{re.escape(expected_num_only)}\b", thumb.subtext):
                issues.append(f"Thumbnail repeated '{expected_num_only}' in both stat_badge and subtext.")
                thumb.subtext = (
                    f"{facts.series[0].title} ({facts.verified_numbers.get('start_year', '')}–"
                    f"{facts.verified_numbers.get('end_year', '')})"
                    if facts.series
                    else "Verified public data breakdown"
                )
                repairs.append("Removed duplicate stat from thumbnail subtext to preserve curiosity gap.")

        if facts.series and thumb.chart_values != facts.series[0].values:
            fact_leaks.append("Thumbnail chart_values drifted from FactGraph primary series.")
            issues.append("Thumbnail chart_values drifted from FactGraph primary series.")
            thumb.chart_values = list(facts.series[0].values)
            thumb.chart_labels = list(facts.series[0].labels)
            repairs.append("Synced thumbnail chart values & labels to FactGraph primary series.")

    candidate_sb = storyboard.model_copy(
        update={
            "beats": beats,
            "thumbnail_spec": thumb,
        }
    )

    # 7. Hard deterministic Pre-TTS & Display Linter
    lint_errors = lint_storyboard_hard(candidate_sb, facts=facts, fail_fast=hard_fail)

    final_lengths = _sentence_lengths(beats)
    final_stdev = round(statistics.pstdev(final_lengths), 2) if len(final_lengths) >= 2 else 0.0

    score = max(
        0.0 if lint_errors else 5.0,
        round(10.0 - 0.7 * len(issues) - 2.0 * len(lint_errors) + 0.4 * len(repairs), 1),
    )
    report = CriticReport(
        passed=(len(lint_errors) == 0) and (len(fact_leaks) == 0 or len(repairs) >= len(fact_leaks)),
        score=min(10.0, max(0.0, score)),
        issues_found=issues,
        repairs_applied=repairs,
        antithesis_hits=antithesis_hits,
        sentence_length_stdev=final_stdev,
        fact_leaks=fact_leaks,
        lint_errors=lint_errors,
    )
    return candidate_sb.model_copy(update={"critic_report": report})
