"""Deterministic pre-flight hygiene gate + Adversarial LLM Editorial Critic (Stage 3)."""

from __future__ import annotations

import json
import re
import statistics
from pathlib import Path
from typing import Any, Literal

from pydantic import BaseModel, Field

from engine.llm.base import LLMProvider
from engine.models import (
    Beat,
    CriticActionItem,
    CriticDimension,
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
    "rewind the tape",
    "budget emergencies",
    "hidden forces emerge",
    "chalk all of this up to",
    "vanished fast",
    "follow the money",
    "household ledgers",
    "shifted dramatically upward",
    "sharp shock",
    "unprecedented pace",
)

_STIFF_UNCONTRACTED_PATTERNS = (
    "it is not",
    "here is the",
    "it is easy to",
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
    ("negate_then_flip", r"\b\w+n['’]t\b[^.!?]{2,90}[.!?]\s+(?:Today|Instead|It|They|Their)\b"),
]

_FALLBACK_ROTATION = [
    VisualComponentType.SPLIT_LEDGER_COMPARISON,
    VisualComponentType.MULTI_SERIES_CHART,
    VisualComponentType.RANKED_BAR_BREAKDOWN,
    VisualComponentType.EDITORIAL_HOOK,
]


class EditorialGateError(RuntimeError):
    """Raised when the adversarial editorial critic returns REVISE or SCRAP."""

    def __init__(self, report: CriticReport, report_path: Path | None = None) -> None:
        self.report = report
        self.report_path = report_path
        blockers = [item for item in report.execution_queue if item.severity == "BLOCKER"]
        detail = "; ".join(f"[{b.beat_id}] {b.problem}" for b in blockers[:3])
        msg = f"Editorial Critic Gate returned VERDICT: {report.verdict}."
        if detail:
            msg += f" Top blockers: {detail}."
        if report_path is not None:
            msg += f" See {report_path}."
        super().__init__(msg)


class _LLMCriticRewrite(BaseModel):
    rewritten_narration: str


class _AdversarialCriticResponse(BaseModel):
    """Strictly typed JSON contract returned by LLM_CRITIC_MODEL."""

    verdict: Literal["SHIP", "REVISE", "SCRAP"]
    scorecard: list[CriticDimension] = Field(default_factory=list)
    execution_queue: list[CriticActionItem] = Field(default_factory=list)


def _sentence_lengths(beats: list[Beat]) -> list[int]:
    lengths: list[int] = []
    for b in beats:
        sents = [s.strip() for s in re.split(r"[.!?]+", b.narration) if s.strip()]
        for s in sents:
            wc = len(re.findall(r"\S+", s))
            if wc > 0:
                lengths.append(wc)
    return lengths


def summarize_chapter_pacing(beats: list[Beat], wps: float = 2.6) -> list[dict[str, Any]]:
    """Group beats by chapter in order and compute word counts and estimated spoken seconds."""
    groups: list[dict[str, Any]] = []
    index_by_key: dict[str, int] = {}

    for b in beats:
        raw_lbl = (b.chapter_label or "").strip()
        m_ch = re.search(r"chapter\s+(\d+)", raw_lbl, re.IGNORECASE)
        key = f"Chapter {m_ch.group(1)}" if m_ch else (raw_lbl or "Chapter 1")
        if key not in index_by_key:
            index_by_key[key] = len(groups)
            groups.append(
                {
                    "chapter": key,
                    "beat_count": 0,
                    "word_count": 0,
                    "target_seconds": 0.0,
                    "est_spoken_seconds": 0.0,
                }
            )
        grp = groups[index_by_key[key]]
        wc = len(re.findall(r"\S+", b.narration))
        grp["beat_count"] += 1
        grp["word_count"] += wc
        grp["target_seconds"] += float(b.target_seconds)
        grp["est_spoken_seconds"] += wc / wps + float(b.pause_after_ms) / 1000.0

    for grp in groups:
        grp["target_seconds"] = round(grp["target_seconds"], 1)
        grp["est_spoken_seconds"] = round(grp["est_spoken_seconds"], 1)
    return groups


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


def build_adversarial_critic_prompt(
    storyboard: Storyboard,
    facts: FactGraph | None,
    preflight_warnings: list[str] | None = None,
) -> tuple[str, str]:
    """Build (system_prompt, user_prompt) for the skeptical finance/YPP adversarial critic."""
    system_prompt = (
        "You are BOTH:\n"
        "1) A skeptical, time-pressed finance/macro YouTube viewer deciding in the first 15 seconds whether to click off.\n"
        "2) A strict YouTube Partner Program (YPP) monetization reviewer screening against mass-produced, templated, "
        "repetitive AI-pipeline content.\n\n"
        "RULES:\n"
        "- Zero sycophancy. Benchmark ruthlessly against top independent motion-editorial finance channels "
        "(Polymatter, How Money Works, Wendover Productions, Economics Explained).\n"
        "- Do NOT invent flaws for the sake of sounding harsh: if a dimension genuinely meets that bar, mark it PASS.\n"
        "- Evaluate these EXACT 4 DIMENSIONS:\n"
        "  1. Click & Hook (First 15s) — first sentence opens a loop (contradiction, surprising number, or sharp question; a bland scene-setting opener like 'Open your…' or 'Imagine…' fails this criterion), concrete opening stakes, thumbnail/hook semantic alignment, zero dead-air spoilers, enters first mechanism cleanly.\n"
        "  2. Writing, Info Density & Pacing — tight chapter arc (Chapter 1 ~45s), zero circular padding/stat repetition, zero basic-math lecturing, zero script/visual contradictions.\n"
        "  3. Spoken Voice & Anti-AI Phrasing — natural contractions, varied rhythm, zero LLM clichés or robotic transitions.\n"
        "  4. Visual & Primary-Source Plan / YPP Risk — varied shotlist, real primary-source artifacts (actual SERFF filings, earnings tables, study pages, real redacted bills with real numbers—not blank boilerplate mockups), low mass-produced template risk.\n\n"
        "STRICT OUTPUT CONTRACT (JSON):\n"
        "- verdict: 'SHIP' (only if all 4 dimensions PASS and 0 BLOCKER items exist), 'REVISE' (fixable BLOCKERs), or 'SCRAP' (fundamental premise/structure failure).\n"
        "- scorecard: EXACTLY 4 CriticDimension objects matching the 4 dimensions above, each with status 'PASS' or 'FAIL' and 1 concise sentence justification.\n"
        "- execution_queue: AT MOST 7 CriticActionItem objects sorted by priority, each tagged severity 'BLOCKER' or 'POLISH', "
        "referencing exact beat_id (or 'thumbnail' / 'outline'), concise problem, and concrete exact_fix."
    )

    outline_lines = [
        f"- Ch {c.chapter_num}: {c.title} (~{c.target_seconds}s) | {c.key_question}"
        for c in storyboard.chapter_outline
    ] or ["(No multi-chapter outline attached)"]

    thumb_lines = [
        f"- {tc.concept_name}: text='{tc.text_overlay}' | visual={tc.focal_visual}"
        for tc in storyboard.thumbnail_concepts
    ] or [
        f"- Legacy ThumbnailSpec: headline='{storyboard.thumbnail_spec.headline}', badge='{storyboard.thumbnail_spec.stat_badge}', subtext='{storyboard.thumbnail_spec.subtext}'"
    ]

    dossier_mechs = []
    dossier_sources = []
    if facts is not None:
        dossier_mechs = [
            f"- {m.title} ({', '.join(m.named_entities)}): {m.summary} [Source: {m.source_name}]"
            for m in facts.mechanisms
        ]
        dossier_sources = [f"{cs.publisher}: {cs.title} ({cs.date})" for cs in facts.cited_sources]

    beats_dump = [
        {
            "beat_id": b.id,
            "act": b.act,
            "chapter": b.chapter_label,
            "shot_type": b.shot_type.value,
            "target_seconds": b.target_seconds,
            "headline": b.headline,
            "source_name": b.source_name,
            "dataset_or_date": b.dataset_or_date,
            "visual_direction": b.visual_direction,
            "narration": b.narration,
        }
        for b in storyboard.beats
    ]

    preflight_block = (
        "\n".join(f"- {w}" for w in preflight_warnings)
        if preflight_warnings
        else "None."
    )

    pacing = summarize_chapter_pacing(storyboard.beats)
    total_est_sec = round(sum(p["est_spoken_seconds"] for p in pacing), 1)
    total_mins = int(total_est_sec // 60)
    total_rem_sec = int(round(total_est_sec % 60))
    pacing_lines = [
        f"- {p['chapter']}: {p['beat_count']} beats, {p['word_count']} words, est. {p['est_spoken_seconds']}s spoken (target_seconds sum={p['target_seconds']}s)"
        for p in pacing
    ]

    user_prompt = (
        f"Episode Title: {storyboard.title}\n"
        f"Topic: {storyboard.topic}\n"
        f"Channel: {storyboard.channel_profile.name} | Preset: {storyboard.channel_profile.theme.preset} | Tone: {storyboard.channel_profile.tone}\n\n"
        f"Chapter Outline:\n" + "\n".join(outline_lines) + "\n\n"
        f"Chapter Pacing Breakdown (estimated at ~156 wpm, total={total_mins}m {total_rem_sec:02d}s):\n"
        + "\n".join(pacing_lines)
        + "\n\n"
        f"Thumbnail Concepts:\n" + "\n".join(thumb_lines) + "\n\n"
        f"Dossier Mechanisms Available:\n" + ("\n".join(dossier_mechs) or "None") + "\n\n"
        f"Dossier Cited Sources:\n" + ("\n".join(f"- {s}" for s in dossier_sources) or "None") + "\n\n"
        f"Deterministic Pre-flight Warnings:\n{preflight_block}\n\n"
        f"Script & Shotlist ({len(beats_dump)} beats, est. {total_est_sec:.0f}s spoken / {sum(b.target_seconds for b in storyboard.beats):.0f}s target):\n"
        f"{json.dumps(beats_dump, indent=2)}"
    )
    return system_prompt, user_prompt


def run_adversarial_critic(
    storyboard: Storyboard,
    facts: FactGraph | None,
    critic_llm: LLMProvider | None,
    preflight_warnings: list[str] | None = None,
) -> tuple[
    Literal["SHIP", "REVISE", "SCRAP", "SKIPPED"],
    str,
    list[CriticDimension],
    list[CriticActionItem],
]:
    """Run the adversarial editorial evaluation using LLM_CRITIC_MODEL (skipped for demo/None)."""
    if critic_llm is None or critic_llm.name == "demo":
        return "SKIPPED", "", [], []

    sys_prompt, user_prompt = build_adversarial_critic_prompt(
        storyboard=storyboard,
        facts=facts,
        preflight_warnings=preflight_warnings,
    )
    resp = critic_llm.complete_json(sys_prompt, user_prompt, _AdversarialCriticResponse)
    queue = list(resp.execution_queue)[:7]
    scorecard = list(resp.scorecard)[:4]
    verdict: Literal["SHIP", "REVISE", "SCRAP"] = resp.verdict

    has_blocker = any(item.severity == "BLOCKER" for item in queue)
    has_fail_dim = any(dim.status == "FAIL" for dim in scorecard)
    if verdict == "SHIP" and (has_blocker or has_fail_dim):
        verdict = "REVISE"

    model_used = getattr(critic_llm, "last_model_used", "") or critic_llm.name
    return verdict, model_used, scorecard, queue


def format_critic_report_md(report: CriticReport, title: str = "") -> str:
    """Format Pre-flight hygiene PASS/FAIL + Adversarial Editorial Verdict cleanly as Markdown."""
    header = f"# Editorial Critic Report — {title}" if title else "# Editorial Critic Report"
    lines: list[str] = [
        header,
        f"- **PREFLIGHT:** `{report.preflight_status}` (sentence stdev={report.sentence_length_stdev}, lint_errors={len(report.lint_errors)}, warnings={len(report.issues_found)})",
        f"- **VERDICT:** `{report.verdict}`",
    ]
    if report.critic_model_used:
        lines.append(f"- **Critic Model:** `{report.critic_model_used}`")
    lines.append("")

    if report.issues_found or report.lint_errors:
        lines.append("## Deterministic Pre-Flight Notes")
        for err in report.lint_errors:
            lines.append(f"- [LINT FAIL] {err}")
        for iss in report.issues_found:
            lines.append(f"- [WARN] {iss}")
        lines.append("")

    if report.scorecard:
        lines.append("## SCORECARD")
        for dim in report.scorecard:
            lines.append(f"- **{dim.dimension}**: `{dim.status}` — {dim.justification}")
        lines.append("")

    if report.execution_queue:
        lines.append("## EXECUTION QUEUE")
        for item in report.execution_queue:
            lines.append(
                f"- **[{item.severity}]** `{item.beat_id}` | {item.problem} -> {item.exact_fix}"
            )
        lines.append("")
    elif report.verdict == "SHIP":
        lines.append("## EXECUTION QUEUE")
        lines.append("- _No blockers or required revisions._")
        lines.append("")
    elif report.verdict == "SKIPPED":
        lines.append("_Adversarial LLM Critic skipped (`--demo-llm` / offline mode)._")
        lines.append("")

    return "\n".join(lines).rstrip() + "\n"


def write_critic_report_md(report: CriticReport, out_path: Path, title: str = "") -> Path:
    """Write episodes/<slug>/03_critic_report.md cleanly to disk."""
    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(format_critic_report_md(report, title=title), encoding="utf-8")
    return out_path


def audit_and_repair_storyboard(
    storyboard: Storyboard,
    facts: FactGraph | None = None,
    llm: LLMProvider | None = None,
    critic_llm: LLMProvider | None = None,
    hard_fail: bool = False,
) -> Storyboard:
    """Run deterministic pre-flight hygiene repairs/lint (PASS/FAIL) + adversarial LLM editorial gate."""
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
                    preflight_status="FAIL",
                    verdict="SCRAP",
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

    # 1. Banned AI clichés, LLM throat-clearing & uncontracted stiffness across ALL beats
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
        for stiff in _STIFF_UNCONTRACTED_PATTERNS:
            if re.search(rf"\b{re.escape(stiff)}\b", lower):
                issues.append(
                    f"Uncontracted AI phrasing '{stiff}' in beat '{b.id}' — prefer natural speech contractions."
                )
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

    # Optional fast LLM copy-edit rewrite pass when online and hygiene issues were flagged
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
                        "Use natural contractions and mix crisp 6-word sentences with concrete explanatory sentences."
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

    # 5. Eliminate consecutive duplicate visual components (distinct CustomScene components are never duplicates)
    for i in range(1, len(beats)):
        if beats[i].visual_component == beats[i - 1].visual_component:
            if (
                beats[i].visual_component == VisualComponentType.CUSTOM_SCENE
                and beats[i].data_payload.get("custom_component")
                != beats[i - 1].data_payload.get("custom_component")
            ):
                continue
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

    # 7. Hard deterministic Pre-Flight Hygiene Linter
    lint_errors = lint_storyboard_hard(candidate_sb, facts=facts, fail_fast=hard_fail)

    # 7b. Multi-chapter pacing pre-flight checks (non-fatal warnings passed to adversarial critic)
    pacing = summarize_chapter_pacing(beats)
    if pacing and pacing[0]["est_spoken_seconds"] > 55.0:
        issues.append(
            f"Chapter 1 pacing warning: estimated {pacing[0]['est_spoken_seconds']}s spoken "
            f"(exceeds ~45-50s target before entering Mechanism #1)."
        )
    if len(storyboard.chapter_outline) >= 3 and len(pacing) < len(storyboard.chapter_outline):
        issues.append(
            f"Chapter coverage warning: script covers {len(pacing)} chapter(s), "
            f"while 03_outline.json specifies {len(storyboard.chapter_outline)} chapters."
        )

    final_lengths = _sentence_lengths(beats)
    final_stdev = round(statistics.pstdev(final_lengths), 2) if len(final_lengths) >= 2 else 0.0
    preflight_ok = (len(lint_errors) == 0) and (len(fact_leaks) == 0 or len(repairs) >= len(fact_leaks))
    preflight_status: Literal["PASS", "FAIL"] = "PASS" if preflight_ok else "FAIL"

    # 8. Adversarial LLM Editorial Gate (runs only after pre-flight passes, skipped for demo/None)
    verdict: Literal["SHIP", "REVISE", "SCRAP", "SKIPPED"] = "SKIPPED"
    critic_model_used = ""
    scorecard: list[CriticDimension] = []
    execution_queue: list[CriticActionItem] = []
    if preflight_ok and critic_llm is not None and critic_llm.name != "demo":
        verdict, critic_model_used, scorecard, execution_queue = run_adversarial_critic(
            storyboard=candidate_sb,
            facts=facts,
            critic_llm=critic_llm,
            preflight_warnings=issues,
        )

    passed = preflight_ok and (verdict in {"SHIP", "SKIPPED"})
    legacy_score = max(
        0.0 if lint_errors else 5.0,
        round(10.0 - 0.7 * len(issues) - 2.0 * len(lint_errors) + 0.4 * len(repairs), 1),
    )
    report = CriticReport(
        passed=passed,
        score=min(10.0, max(0.0, legacy_score)),
        preflight_status=preflight_status,
        verdict=verdict,
        critic_model_used=critic_model_used,
        scorecard=scorecard,
        execution_queue=execution_queue,
        issues_found=issues,
        repairs_applied=repairs,
        antithesis_hits=antithesis_hits,
        sentence_length_stdev=final_stdev,
        fact_leaks=fact_leaks,
        lint_errors=lint_errors,
    )
    return candidate_sb.model_copy(update={"critic_report": report})
