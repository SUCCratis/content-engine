"""Spoken-first documentary prompt assembler, multi-chapter outliner, and storyboard compiler."""

from __future__ import annotations

import json
import re
from pathlib import Path

from pydantic import BaseModel, Field

from engine.llm.base import LLMProvider
from engine.models import (
    Beat,
    ChannelProfile,
    ChapterOutline,
    CueSpec,
    FactGraph,
    SfxCue,
    ShotType,
    Storyboard,
    ThumbnailConcept,
    ThumbnailSpec,
    VisualComponentType,
)
from engine.narrative.asset_briefs import (
    extract_grounded_dossier_numbers,
    format_channel_art_direction,
    validate_thumbnail_concepts,
)
from engine.narrative.data_inventory import (
    MAX_USES_PER_SERIES,
    build_data_inventory,
    check_beat_ref,
    collect_used_refs,
    format_inventory_for_prompt,
)
from engine.narrative.script_io import strip_script_wrappers
from engine.research.verifier import rebase_to_100


class _OutlineAndThumbnailsDraft(BaseModel):
    """Strictly typed schema for multi-chapter outline + curiosity-gap thumbnail concepts."""

    episode_title: str
    # Required (no default): with a default the schema marks them optional and the model may skip them.
    chapters: list[ChapterOutline]
    thumbnail_concepts: list[ThumbnailConcept]


def assemble_script_prompt(
    facts: FactGraph,
    channel: ChannelProfile,
    producer_note: str = "",
    target_minutes: int = 7,
    chapter: int | None = 1,
    chapter_outline: list[ChapterOutline] | None = None,
    prior_context: str = "",
    start_beat_num: int = 1,
    total_chapters: int | None = None,
    used_data_refs: dict[str, int] | None = None,
) -> str:
    """Assemble the exact full prompt package used for both API auto-writing and 02_script_prompt.md."""
    data_inventory_block = format_inventory_for_prompt(build_data_inventory(facts), used_data_refs)
    macro_summary = []
    for s in facts.series:
        if s.series_id:
            macro_summary.append(
                {
                    "id": s.id,
                    "title": s.title,
                    "series_id": s.series_id,
                    "labels": s.labels,
                    "values": s.values,
                    "total_pct_change": s.total_pct_change,
                    "cagr_pct": s.cagr_pct,
                    "source_name": s.source_name,
                    "source_url": s.source_url,
                    "dataset_or_date": s.dataset_or_date,
                }
            )

    mechanisms_summary = [m.model_dump(mode="json") for m in facts.mechanisms]
    sources_summary = [cs.model_dump(mode="json") for cs in facts.cited_sources]
    facts_summary = [f.model_dump(mode="json") for f in facts.facts]

    outline_block = ""
    scope_rule = (
        "2. TIGHT PACING & MECHANISM ENTRY (NO REPETITIVE PADDING): Keep Chapter 1 tight (~45s, 4–6 beats max if writing the intro). "
        "Deliver the hook + core macro divergence ONCE—NEVER restate the same percentage five ways or explain basic compounding math. "
        "Enter Mechanism #1 from the dossier using REAL NAMED ENTITIES before 0:50."
    )
    if chapter_outline and chapter is not None:
        active_ch = next((c for c in chapter_outline if c.chapter_num == chapter), chapter_outline[0])
        later_chs = [c for c in chapter_outline if c.chapter_num > active_ch.chapter_num]
        active_mechs = "; ".join(active_ch.mechanisms_covered) if active_ch.mechanisms_covered else "Macro setup & core puzzle"
        outline_lines = [
            f"ACTIVE CHAPTER ASSIGNMENT (WRITE ONLY THIS CHAPTER):",
            f"- Chapter {active_ch.chapter_num}: {active_ch.title} (~{active_ch.target_seconds}s)",
            f"  Key Question: {active_ch.key_question}",
            f"  Assigned Scope / Mechanisms: {active_mechs}",
        ]
        if later_chs:
            outline_lines.append("")
            outline_lines.append(
                "RESERVED FOR LATER CHAPTERS (TEASE ONLY — DO NOT SPOIL THEIR SPECIFIC STATS, CARRIER RATIOS, OR PUNCHLINES IN THIS CHAPTER):"
            )
            for lc in later_chs:
                lmechs = "; ".join(lc.mechanisms_covered) if lc.mechanisms_covered else lc.key_question
                outline_lines.append(
                    f"- Chapter {lc.chapter_num}: {lc.title} (~{lc.target_seconds}s) — {lc.key_question} [RESERVED: {lmechs}]"
                )
            ch_pace_note = (
                "Keep Chapter 1 crisp at ~45 seconds (6–8 tight beats, ~105–125 spoken words) so viewers reach Mechanism #1 before 0:50—never pad one macro percentage across 2 minutes!"
                if active_ch.chapter_num == 1
                else f"Stay crisp and information-dense inside Chapter {active_ch.chapter_num} (~{active_ch.target_seconds}s)."
            )
            scope_rule = (
                f"2. STRICT CHAPTER SCOPE & NO REPETITIVE PADDING (NO SPOILERS FOR CHAPTERS {later_chs[0].chapter_num}–{later_chs[-1].chapter_num}): "
                f"Stay strictly inside Chapter {active_ch.chapter_num}'s assigned arc ({active_ch.title}). {ch_pace_note} "
                "Do NOT dump stats, carrier combined ratios, or underwriting turnarounds reserved for later chapters inside Chapter 1! "
                "In your closing bridge beat, TEASE the upcoming chapters' questions without giving away their numbers or punchlines."
            )
        outline_block = "\n" + "\n".join(outline_lines) + "\n"
    elif chapter_outline and chapter is None:
        outline_lines = [
            f"FULL MULTI-CHAPTER EPISODE OUTLINE (~{target_minutes} minutes total — WRITE ALL CHAPTERS SEQUENTIALLY):"
        ]
        for ch in chapter_outline:
            cmechs = "; ".join(ch.mechanisms_covered) if ch.mechanisms_covered else ch.key_question
            outline_lines.append(
                f"- Chapter {ch.chapter_num}: {ch.title} (~{ch.target_seconds}s) — {ch.key_question} [Mechanisms: {cmechs}]"
            )
        outline_block = "\n" + "\n".join(outline_lines) + "\n"
        scope_rule = (
            "2. TIGHT MULTI-CHAPTER PACING & MECHANISM ENTRY (NO REPETITIVE PADDING): "
            "Keep Chapter 1 tight at ~45 seconds (6–8 beats) so viewers enter Mechanism #1 before 0:50. "
            "Deliver the hook + core macro divergence ONCE—never restate the same percentage across multiple chapters. "
            "Write every chapter sequentially to reach the full target runtime."
        )

    art_direction_block = format_channel_art_direction(channel)
    grammar = channel.visual_grammar

    producer_block = (
        f"\nPRODUCER NOTE (MUST HONOR):\n{producer_note.strip()}\n"
        if producer_note.strip()
        else ""
    )

    prior_block = (
        f"\n=== PRIOR CHAPTERS ALREADY WRITTEN (DO NOT REPEAT — CONTINUE SEAMLESSLY) ===\n"
        f"{prior_context.strip()}\n"
        "Do NOT re-introduce the episode or re-state numbers already delivered above. "
        "Pick up directly from the prior chapter's closing bridge.\n"
        if prior_context.strip()
        else ""
    )

    if chapter is None:
        chapter_role_line = f"the FULL {target_minutes}-minute documentary (Chapters 1–{len(chapter_outline) if chapter_outline else 5})"
        act_rule = "Use `act=hook` on beat 1, `act=act1` for Chapter 1, `act=act2` / `act=act3` for middle chapters, and `act=payoff` for the final chapter."
        title_rule = "# <Punchy Documentary Title>\n\n"
        example_chapter = "Chapter 1"
    else:
        active_sec = next(
            (c.target_seconds for c in (chapter_outline or []) if c.chapter_num == chapter),
            45 if chapter == 1 else 90,
        )
        if chapter == 1:
            chapter_target_hint = (
                "~45 seconds spoken (6–8 tight beats, ~105–125 spoken words total; "
                "deliver hook + core macro divergence ONCE and enter Mechanism #1 before 0:50)"
            )
            act_rule = "Use `act=hook` on beat 1 and `act=act1` on the remaining Chapter 1 beats."
        else:
            min_beats = max(6, round(active_sec / 6.5))
            max_beats = max(8, round(active_sec / 5.0))
            min_words = int(active_sec * 2.3)
            max_words = int(active_sec * 2.6)
            chapter_target_hint = (
                f"~{active_sec} seconds spoken ({min_beats}–{max_beats} beats, "
                f"~{min_words}–{max_words} spoken words total)"
            )
            is_final = total_chapters is not None and chapter >= total_chapters
            if is_final:
                act_rule = "Use `act=payoff` for this final chapter's beats."
            elif chapter >= 4:
                act_rule = "Use `act=act3` for this chapter's beats."
            else:
                act_rule = "Use `act=act2` for this chapter's beats."
        chapter_role_line = f"Chapter {chapter} ({chapter_target_hint}, part of a {target_minutes}-minute documentary)"
        title_rule = (
            "# <Punchy Documentary Title>\n\n"
            if chapter == 1
            else "(Output ONLY `## Beat: ...` blocks — do NOT emit a `# Title` line.)\n\n"
        )
        example_chapter = f"Chapter {chapter}"

    b_first = f"b{start_beat_num:02d}"
    b_second = f"b{start_beat_num + 1:02d}"

    return f"""You are writing {chapter_role_line} for "{channel.name}" ({channel.tagline}).
Editorial lens: {channel.editorial_lens.strip()}

=== CHANNEL ART DIRECTION (STRICTLY ENFORCE IN EVERY VisualDirection) ===
{art_direction_block}

=== GROUNDED DOSSIER (USE ONLY THESE VERIFIED NUMBERS, ENTITIES & SOURCES) ===
Topic: {facts.topic}
Verified Macro Series (FRED / BLS):
{json.dumps(macro_summary, indent=2)}

Verified Causal Mechanisms (with per-claim provenance):
{json.dumps(mechanisms_summary, indent=2)}

Cited Industry / News Sources:
{json.dumps(sources_summary, indent=2)}

Verified Facts:
{json.dumps(facts_summary, indent=2)}

=== DATA INVENTORY (THE ONLY NUMBERS A CHART OR STAT CARD CAN SHOW) ===
{data_inventory_block}
{outline_block}{prior_block}{producer_block}
=== NON-NEGOTIABLE DOCUMENTARY WRITING RULES ===
1. OPENING HOOK (Sentence 1, max ~14 words): The first sentence must open a loop the viewer needs closed: a contradiction ("X should be cheaper. It isn't."), a surprising number set against what people expect, or a sharp question the video answers. Make it concrete (a real number from the dossier, a named thing, a real place), never a scene-setting instruction: NO "Open your…", "Imagine…", "Picture this…", "Have you ever…", "Look at…", "In today's world…". Sentence 2 may raise the stakes; the payoff waits until the video explains it. NEVER use abstract AI throat-clearing: "household ledgers", "macroeconomic baselines", "shifted dramatically upward", "sharp shock", "stark trajectory", "cost structure fractured", "unprecedented pace", "welcome back", "let's dive in".
{scope_rule}
3. STRICT PER-BEAT PROVENANCE & ZERO INVENTED NUMBERS: Every single beat MUST cite its OWN exact `Source:`, `SourceURL:`, and `DatasetOrDate:` from the dossier above. NEVER attribute an industry study or a company's figure to a government statistics agency (or vice versa)! NEVER invent any dollar figure, percentage, carrier loss, or study not in the Grounded Dossier above.
4. PLAIN-ENGLISH JARGON TRANSLATION: Whenever you introduce a technical finance, insurance, or macro term (such as "CAGR", "basis points", or an industry ratio), immediately translate it into plain English in one short phrase on first use (e.g., "a 103 percent ratio—meaning it paid out a dollar and three cents for every dollar it took in").
5. EXPLICIT TIME CUES ON YEAR SHIFTS: Keep chronology crystal clear. Whenever narration shifts backward or forward in time (e.g., jumping from 2024 data back to 2023 figures, or from 2020 to 2026), state the explicit year aloud in that sentence ("Back in 2023...", "By early 2024...") so listeners never lose track of the timeline.
6. ANTI-LLM NATURAL VOICE, BREATHING ROOM & VISUAL GROUNDING:
   - Use natural spoken contractions (`it's`, `here's`, `that's`, `didn't`, `won't`). Avoid stiff uncontracted phrasing (`"it is not"`, `"here is the"`, `"it is easy to"`).
   - STRICTLY BAN AI transitional clichés: `"rewind the tape"`, `"budget emergencies"`, `"hidden forces emerge"`, `"chalk all of this up to"`, `"vanished fast"`, `"follow the money"`.
   - NEVER explain basic math to finance viewers (ban filler like `"meaning higher rates stacked on top of higher rates year after year"`).
   - Narration MUST ONLY reference items, categories, or headlines actually visible in THAT beat's graphic—never mention items absent from the on-screen visual.
   - Aim for at most ONE key statistic per beat, and include narrative/explanatory beats so key facts land cleanly without machine-gunning 15+ figures in 75 seconds.
7. SPOKEN-FIRST ENGLISH FOR TTS:
   - Write natural spoken English. NEVER include `=`, parentheses `()`, base-period strings like `1982-84`, or `"jump of plus X%"`.
   - Spell out single-digit counts before nouns ("four ultrasonic sensors", "two states", "three carriers") so TTS never blurs "4" with "for" or "2" with "to".
   - Mix crisp 4-8 word punchy sentences with 14-22 word analytical sentences for human rhythm.
   - Use the "negate, then flip" pattern ('X isn't Y. It's Z.', 'That wasn't A. It was B.', 'shouldn't... Today, it does.') at most twice per episode; state the point directly and carry the thought across beats with varied, multi-clause sentences.
8. SHOTLIST PACING & REAL PRIMARY-SOURCE ARTIFACTS (`4 to 7 seconds per beat`):
   - Number beat IDs sequentially starting at `{b_first}_<short_slug>` (then `{b_second}_...`). {act_rule}
   - NEVER emit two consecutive beats with the same `shot=` type; use {grammar.heroes_per_chapter} `media_or_3d_hero` beats per chapter, and no shot type may fill more than {int(grammar.max_shot_share * 100)}% of the beats.
   - Alternate cleanly across these 4 shot types (`shot=`):
     - `data_chart` (a time series or comparison bars from the DATA INVENTORY)
     - `stat_callout` (brief kinetic single-figure punch from the DATA INVENTORY)
     - `editorial_clipping` (REAL primary-source artifacts only: actual regulatory filings, company earnings tables, research report pages, official statistics releases, or real documents with actual numbers — NEVER blank `■■■■` forms or fabricated CSS newspaper mockups)
     - `media_or_3d_hero` (a real photo, an editorial illustration, a Blender 3D clip, or a CUSTOM SCENE)
   - CUSTOM SCENES ({grammar.custom_scenes_per_episode} per episode, never more than one per chapter, at the moments a mechanism is hardest to picture): a `media_or_3d_hero` beat with `CustomComponent: <PascalCaseName>` and `SceneBrief: <one or two sentences: what moves, in what order, synced to which spoken phrase>`. A custom scene is a bespoke animated diagram (a threshold being crossed, money flowing between parties, parts stacking into a cost), drawn with shapes and short labels — it shows NO number that is not in the DATA INVENTORY. Each scene name is used once.
9. DATA BEATS ARE BUDGETED — EVERY CHART AND STAT CARD NAMES ITS DATA:
   - Every `data_chart` and `stat_callout` beat MUST include a `Data:` line with one ref from the DATA INVENTORY (copy it exactly). Other shot types have no `Data:` line.
   - `data_chart` takes `line:` or `bars:` refs; `stat_callout` takes one `stat:` ref. Combine two time series on one chart with `line:<a> + line:<b>`.
   - Each `stat:` and `bars:` ref may be used by ONE beat in the whole episode. A `line:` series may be used by at most {MAX_USES_PER_SERIES} beats, and a reuse MUST change the emphasis: `line:<id>@<label>` draws up to that label and marks it; `line:<id>@<label>..` zooms from that label to the end.
   - NEVER use a ref marked USED UP. When the inventory runs out, carry the argument with `editorial_clipping` and `media_or_3d_hero` beats instead — never invent a number or reuse a chart.
   - A `stat_callout` beat's narration MUST say its figure in digits as the inventory shows it (e.g. "22.6 percent", "$4.9 billion"), dropping a trailing ".0" ("54 percent", never "54.0 percent", which the voice reads as "point zero"), and its `Source:` / `SourceURL:` / `DatasetOrDate:` MUST be that inventory item's own source.
   - Every `VisualDirection:` MUST strictly match the Channel Art Direction above.
   - Emit ONLY 1 `[CUE ...]` line per beat referencing an exact verbatim phrase from THAT beat's narration (never repeat cues from other beats).
   - Sound effects are rare: add `sfx=` to a cue ONLY on a chapter's first beat or a `Voice: key` beat (about one per chapter). Every other cue has no `sfx=`.
10. KEY LINES (optional): The opener and the final beat are always voiced with the channel's crisper premium voice. You MAY add a `Voice: key` line to at most 3 other beats in the whole episode — only the biggest reveal or turning-point lines. Most beats have no `Voice:` line.

=== REQUIRED OUTPUT FORMAT (PURE MARKDOWN, NO OUTER CODE FENCES) ===
Output ONLY clean Markdown following this exact structure:

{title_rule}## Beat: {b_first}_hook | shot=media_or_3d_hero | act={'hook' if (chapter is None or chapter == 1) else ('payoff' if total_chapters and chapter >= total_chapters else 'act2')} | pause=350ms | duration=6s
Chapter: {example_chapter} — <Short Chapter Name>
Headline: <Short Editorial Headline>
Source: <Exact Source Name from Dossier>
SourceURL: <Exact URL from Dossier>
DatasetOrDate: <Exact Dataset or Date>
VisualDirection: <Concrete 1-sentence direction strictly honoring the Channel Art Direction above>

<Spoken narration paragraph for this 4-7 second beat.>

[CUE stage=1 action=reveal sfx=impact]: <exact verbatim phrase from this beat's narration>

## Beat: {b_second}_... | shot=data_chart | act=...
Chapter: ...
Headline: ...
Source: <the inventory item's source>
SourceURL: ...
DatasetOrDate: ...
Data: <one ref from the DATA INVENTORY, e.g. line:<series_id>>
VisualDirection: ...

## Beat: ... | shot=data_chart | act={'act1' if (chapter is None or chapter == 1) else ('payoff' if total_chapters and chapter >= total_chapters else 'act2')} | pause=450ms | duration=7s
...
"""


def generate_outline_and_thumbnails(
    facts: FactGraph,
    channel: ChannelProfile,
    writer_llm: LLMProvider,
    target_minutes: int = 7,
    producer_note: str = "",
) -> tuple[str, list[ChapterOutline], list[ThumbnailConcept]]:
    """Generate a full multi-chapter documentary outline and 2-3 curiosity-gap thumbnail concepts."""
    if writer_llm.name == "demo":
        chapters = [
            ChapterOutline(
                chapter_num=1,
                title="The Sticker Shock vs. The Real Bill",
                target_seconds=45,
                key_question="Why did monthly bills jump while broader inflation cooled?",
                mechanisms_covered=[facts.mechanisms[0].title] if facts.mechanisms else ["Macro setup"],
            ),
            ChapterOutline(
                chapter_num=2,
                title=facts.mechanisms[0].title if facts.mechanisms else "Mechanism 1: Structural Cost Shift",
                target_seconds=90,
                key_question="What first structural shift pushed base costs higher?",
                mechanisms_covered=[facts.mechanisms[0].title] if facts.mechanisms else ["Mechanism 1"],
            ),
            ChapterOutline(
                chapter_num=3,
                title=facts.mechanisms[1].title if len(facts.mechanisms) > 1 else "Mechanism 2: Repair & Severity",
                target_seconds=90,
                key_question="Why did minor incidents turn into outsized claims?",
                mechanisms_covered=[facts.mechanisms[1].title] if len(facts.mechanisms) > 1 else ["Mechanism 2"],
            ),
            ChapterOutline(
                chapter_num=4,
                title=facts.mechanisms[2].title if len(facts.mechanisms) > 2 else "Mechanism 3: Spillover & Litigation",
                target_seconds=95,
                key_question="Which third force keeps upward pressure on every bill?",
                mechanisms_covered=[facts.mechanisms[2].title] if len(facts.mechanisms) > 2 else ["Mechanism 3"],
            ),
            ChapterOutline(
                chapter_num=5,
                title="The New Structural Floor",
                target_seconds=70,
                key_question="Why won't bills return to 2019 baselines even when inflation cools?",
                mechanisms_covered=["Permanent cost floor & recovery"],
            ),
        ]
        concepts = [
            ThumbnailConcept(
                concept_name="The Two Keys",
                focal_visual="Close-up editorial photograph of two house keys on warm paper with a red stamp reading 2X BILL",
                text_overlay="THE 2X TRAP",
                curiosity_gap="Shows the doubled burden visually without spoiling the exact rate mechanism.",
                why_it_works="Single tangible object + 3-word tension outperforms cluttered charts on mobile.",
            ),
            ThumbnailConcept(
                concept_name="The Frozen Door",
                focal_visual="Minimalist editorial illustration of a house locked inside an ice block with a 3% tag",
                text_overlay="LOCKED IN",
                curiosity_gap="Makes viewers ask why homeowners refuse to sell.",
                why_it_works="High visual contrast and instant narrative intrigue in 2 words.",
            ),
        ]
        return facts.topic, chapters, concepts

    mechs_text = "\n".join(
        f"- {m.title} ({', '.join(m.named_entities)}): {m.summary} [Source: {m.source_name}]"
        for m in facts.mechanisms
    )
    art_direction = format_channel_art_direction(channel)
    grounded_dollars, grounded_pcts = extract_grounded_dossier_numbers(facts)
    dollars_str = ", ".join(f"${d:,.0f}" for d in sorted(grounded_dollars)) or "None"
    pcts_str = ", ".join(f"{p:g}%" for p in sorted(grounded_pcts)) or "None"

    sys_prompt = (
        f"You are the executive producer for '{channel.name}'. "
        "Design a gripping multi-chapter documentary outline and 3 high-CTR YouTube thumbnail concepts. "
        "THUMBNAIL RULES (NON-NEGOTIABLE):\n"
        "1) Strictly BAN chart-card summaries that spoil the answer.\n"
        "2) Each thumbnail concept MUST have ONE concrete focal visual and a 2-to-4 word curiosity-gap text overlay.\n"
        "3) SEMANTIC CLARITY & OPENING PAYOFF: Every percentage or dollar overlay MUST unambiguously modify the right noun "
        "(e.g., never stack '+52.6%' directly over 'BUILT TO TOTAL', which reads like 52.6% of cars are totaled), and the thumbnail hook must pay off inside the opening minute (no bait-and-switch).\n"
        "4) CHANNEL ART DIRECTION: Strictly honor the channel's visual theme and palette below.\n"
        "5) STRICT NUMBER GROUNDING: Any dollar ($) or percentage (%) figure in text_overlay MUST exist in the "
        "Grounded Dossier Numbers below. NEVER invent unverified dollar figures (like '$4,000'). "
        "If no punchy grounded number fits, use a non-numeric curiosity hook (e.g., 'TOTALED FOR THIS?', 'THE HIDDEN BILL')."
    )
    user_prompt = (
        f"Topic: {facts.topic}\n"
        f"Target Documentary Length: {target_minutes} minutes (~{target_minutes * 60} seconds across 5 chapters)\n"
        f"Verified Hook Thesis: {facts.hook_thesis}\n"
        f"Verified Mechanisms:\n{mechs_text}\n\n"
        f"Grounded Dossier Numbers:\n"
        f"- Grounded Dollar Figures: {dollars_str}\n"
        f"- Grounded Percentage Figures: {pcts_str}\n\n"
        f"Channel Art Direction:\n{art_direction}\n\n"
        "Return:\n"
        "1) A crisp episode_title.\n"
        "2) 5 ChapterOutlines (Chapters 1–5) totaling roughly the target duration (~360–420s for 7 min): "
        "Chapter 1 MUST be strictly 45 seconds (40–50s: hook + core macro divergence + fast transition into Mechanism #1 before 0:50), "
        "Chapters 2–4 MUST each cover one distinct dossier mechanism (~80–100s each), and "
        "Chapter 5 MUST synthesize the structural floor (~65–80s).\n"
        "3) 3 distinct ThumbnailConcepts strictly matching the Channel Art Direction, Semantic Clarity, and Grounded Dossier Numbers."
    )
    note = producer_note.split("\n## ", 1)[0].strip()  # the editorial part, not asset lists
    if note and not note.startswith("<!--"):
        user_prompt += f"\n\nPRODUCER NOTE (MUST HONOR; it may override the chapter timings above):\n{note}"
    draft = writer_llm.complete_json(sys_prompt, user_prompt, _OutlineAndThumbnailsDraft)
    if not draft.chapters:  # never write an empty script from an empty outline
        draft = writer_llm.complete_json(
            sys_prompt, user_prompt + "\n\nYour previous answer had NO chapters. Return all 5 chapters.",
            _OutlineAndThumbnailsDraft,
        )
        if not draft.chapters:
            raise RuntimeError("Writer returned an outline with no chapters twice; nothing was written.")

    thumb_errors = validate_thumbnail_concepts(draft.thumbnail_concepts, facts, channel)
    if thumb_errors:
        repair_prompt = (
            f"{user_prompt}\n\n"
            "YOUR PREVIOUS DRAFT VIOLATED THESE HARD RULES — FIX ALL OF THEM NOW:\n"
            + "\n".join(f"- {e}" for e in thumb_errors)
            + "\nKeep the chapter outline strong, and rewrite the thumbnail concepts so every $/% overlay "
            "is grounded in the dossier (or non-numeric) and every focal_visual strictly follows the Channel Art Direction."
        )
        draft = writer_llm.complete_json(sys_prompt, repair_prompt, _OutlineAndThumbnailsDraft)

    chapters_sorted = sorted(draft.chapters, key=lambda c: c.chapter_num)
    if chapters_sorted and chapters_sorted[0].chapter_num == 1:
        ch1 = chapters_sorted[0]
        if ch1.target_seconds > 50 or ch1.target_seconds < 35:
            chapters_sorted[0] = ch1.model_copy(update={"target_seconds": 45})

    return draft.episode_title, chapters_sorted, draft.thumbnail_concepts


def write_auto_script_md(
    facts: FactGraph,
    channel: ChannelProfile,
    writer_llm: LLMProvider,
    out_script_path: Path,
    prompt_text: str,
) -> str:
    """Invoke writer_llm to produce clean spoken-first 03_script.md and return last_model_used."""
    raw = writer_llm.complete_text(
        system_prompt=(
            "You are a senior investigative documentary scriptwriter for The Economist, FT, and Vox. "
            "Output ONLY clean Markdown matching the requested beat format, with zero outer code fences."
        ),
        user_prompt=prompt_text,
    )
    cleaned = strip_script_wrappers(raw)
    out_script_path = Path(out_script_path)
    out_script_path.parent.mkdir(parents=True, exist_ok=True)
    out_script_path.write_text(cleaned.rstrip() + "\n", encoding="utf-8")
    return writer_llm.last_model_used


_BEAT_HDR_LINE_RE = re.compile(r"^(##\s+Beat:\s*)([^\s|]+)(.*)$", re.IGNORECASE)


def _normalize_chapter_beats(
    chapter_md: str,
    seen_beat_ids: set[str],
    next_beat_num: int,
) -> tuple[str, int, list[str], str]:
    """Strip stray `# Title` lines, ensure unique beat IDs, and extract headlines + closing narration."""
    lines_out: list[str] = []
    headlines: list[str] = []
    last_narration_lines: list[str] = []
    in_beat = False
    beat_count = 0

    for raw_line in chapter_md.splitlines():
        stripped = raw_line.strip()
        if not in_beat and stripped.startswith("# "):
            continue

        m_hdr = _BEAT_HDR_LINE_RE.match(stripped)
        if m_hdr:
            in_beat = True
            beat_count += 1
            raw_id = m_hdr.group(2)
            rest = m_hdr.group(3)
            bid = raw_id
            if bid in seen_beat_ids:
                suffix = re.sub(r"^b\d+_", "", raw_id)
                bid = f"b{next_beat_num + beat_count - 1:02d}_{suffix}" if suffix else f"b{next_beat_num + beat_count - 1:02d}"
                while bid in seen_beat_ids:
                    bid = f"{bid}_{beat_count}"
            seen_beat_ids.add(bid)
            last_narration_lines = []
            lines_out.append(f"{m_hdr.group(1)}{bid}{rest}")
            continue

        if stripped.startswith("Headline:"):
            headlines.append(stripped.split(":", 1)[1].strip())
        elif (
            in_beat
            and stripped
            and not stripped.startswith(
                (
                    "Chapter:",
                    "Sublabel:",
                    "Source:",
                    "SourceURL:",
                    "DatasetOrDate:",
                    "VisualDirection:",
                    "Data:",
                    "Voice:",
                    "Visual:",
                    "CustomComponent:",
                    "SceneBrief:",
                    "AssetFile:",
                    "[CUE ",
                )
            )
        ):
            last_narration_lines.append(stripped)

        lines_out.append(raw_line)

    cleaned_md = "\n".join(lines_out).strip()
    last_narration = " ".join(last_narration_lines).strip()
    return cleaned_md, beat_count, headlines, last_narration


def write_multi_chapter_script_md(
    facts: FactGraph,
    channel: ChannelProfile,
    writer_llm: LLMProvider,
    chapters: list[ChapterOutline],
    episode_title: str,
    out_script_path: Path,
    out_prompt_path: Path | None = None,
    producer_note: str = "",
    target_minutes: int = 7,
) -> tuple[str, list[str]]:
    """Sequentially generate all chapters via writer_llm and stitch into a single 03_script.md."""
    ordered_chapters = sorted(chapters, key=lambda c: c.chapter_num)
    sys_prompt = (
        "You are a senior investigative documentary scriptwriter for The Economist, FT, and Vox. "
        "Output ONLY clean Markdown matching the requested beat format, with zero outer code fences."
    )

    next_beat_num = 1
    seen_beat_ids: set[str] = set()
    prior_summaries: list[str] = []
    chapter_blocks: list[str] = []
    prompt_blocks: list[str] = []
    models_used: list[str] = []

    for ch in ordered_chapters:
        prompt_text = assemble_script_prompt(
            facts=facts,
            channel=channel,
            producer_note=producer_note,
            target_minutes=target_minutes,
            chapter=ch.chapter_num,
            chapter_outline=ordered_chapters,
            prior_context="\n\n".join(prior_summaries),
            start_beat_num=next_beat_num,
            total_chapters=len(ordered_chapters),
            used_data_refs=collect_used_refs("\n\n".join(chapter_blocks)),
        )
        prompt_blocks.append(prompt_text)

        raw = writer_llm.complete_text(system_prompt=sys_prompt, user_prompt=prompt_text)
        cleaned = strip_script_wrappers(raw)
        if "## Beat:" not in cleaned:
            retry_prompt = (
                f"{prompt_text}\n\n"
                "YOUR PREVIOUS RESPONSE CONTAINED NO `## Beat: ...` BLOCKS. "
                "Output ONLY valid Markdown `## Beat: ...` blocks now."
            )
            raw = writer_llm.complete_text(system_prompt=sys_prompt, user_prompt=retry_prompt)
            cleaned = strip_script_wrappers(raw)

        if writer_llm.last_model_used:
            models_used.append(writer_llm.last_model_used)

        norm_md, beat_count, headlines, last_narration = _normalize_chapter_beats(
            cleaned, seen_beat_ids=seen_beat_ids, next_beat_num=next_beat_num
        )
        next_beat_num += max(beat_count, 1)
        if norm_md:
            chapter_blocks.append(norm_md)

        hl_str = "; ".join(headlines[:6]) if headlines else ch.title
        summary_entry = (
            f"Chapter {ch.chapter_num} ({ch.title}) — Covered: {hl_str}\n"
            f"Closing beat narration: {last_narration}"
        )
        prior_summaries.append(summary_entry)

    full_script = f"# {episode_title}\n\n" + "\n\n".join(chapter_blocks).rstrip() + "\n"
    out_script_path = Path(out_script_path)
    out_script_path.parent.mkdir(parents=True, exist_ok=True)
    out_script_path.write_text(full_script, encoding="utf-8")

    if out_prompt_path is not None:
        out_prompt_path = Path(out_prompt_path)
        out_prompt_path.parent.mkdir(parents=True, exist_ok=True)
        out_prompt_path.write_text("\n\n---\n\n".join(prompt_blocks).rstrip() + "\n", encoding="utf-8")

    last_model = models_used[-1] if models_used else writer_llm.last_model_used
    return last_model, models_used


def _extract_beat_date_span(beat: Beat, facts: FactGraph) -> str:
    """Derive a crisp human-readable date span like '2019–2026' or '2023' for a beat."""
    ds = beat.dataset_or_date or ""
    m_range = re.search(
        r"\b(20\d{2})(?:-\d{2}(?:-\d{2})?)?\s*(?:to|–|-|through|and)\s*(20\d{2})\b",
        f"{beat.narration} {ds}",
        re.IGNORECASE,
    )
    if m_range:
        return f"{m_range.group(1)}–{m_range.group(2)}"
    m_month = re.search(r"\b((?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\s+20\d{2})\b", f"{beat.narration} {ds}")
    if m_month:
        return m_month.group(1)
    m_single = re.search(r"\b(20\d{2})\b", f"{ds} {beat.headline} {beat.narration}")
    if m_single:
        return m_single.group(1)
    sy = facts.verified_numbers.get("start_year", "")
    ey = facts.verified_numbers.get("end_year", "")
    return f"{sy}–{ey}" if sy and ey else ""


def _extract_beat_hero_stat(beat: Beat, fallback: str = "") -> str:
    """The first figure in a beat's own text, exactly as written (never adds a sign)."""
    text = f"{beat.narration} {beat.headline} {beat.visual_direction}"
    m_pct = re.search(r"([+-]?\d+(?:\.\d+)?)\s*(?:%|percent)\b", text, re.IGNORECASE)
    if m_pct:
        return f"{m_pct.group(1)}%"
    m_dol = re.search(r"\$\s*(\d{1,3}(?:,\d{3})+|\d+(?:\.\d+)?)\s*(billion|million|thousand|B|M|K)?\b", text, re.IGNORECASE)
    if m_dol:
        suffix = f" {m_dol.group(2)}" if m_dol.group(2) else ""
        return f"${m_dol.group(1)}{suffix}"
    return fallback


def _clipping_payload(b: Beat, payload: dict, date_span: str) -> dict:
    return {
        **{k: v for k, v in payload.items() if k in {"asset_file", "asset_kind", "highlight_box", "highlight_band"}},
        "caption": b.visual_direction or b.sublabel,
        "highlight_label": _extract_beat_hero_stat(b, ""),
        "date_span": date_span,
    }


def _line_payload(items: list, ref, date_span: str) -> dict:
    primary = items[0].series
    secondary = items[1].series if len(items) > 1 else None
    labels = list(primary.labels)
    values = rebase_to_100(primary.values)
    payload: dict = {
        "labels": labels,
        "values": values,
        "unit": "",
        "primary_label": primary.title,
        "primary_tone": "danger",
        "secondary_label": secondary.title if secondary else "",
        "secondary_unit": "",
        "secondary_values": None,
        "threshold_label": None,
        "threshold_index": None,
        "shared_axis": True,
        "rebased_to_100": True,
        "date_span": date_span,
        "axis_subtitle": (
            f"{'Both series i' if secondary else 'I'}ndexed to {labels[0]} = 100 ({date_span})"
            if date_span
            else f"Indexed to {labels[0]} = 100"
        ),
    }
    if secondary is not None:
        sec_by_label = dict(zip(secondary.labels, rebase_to_100(secondary.values)))
        if all(lbl in sec_by_label for lbl in labels):
            payload["secondary_values"] = [sec_by_label[lbl] for lbl in labels]
            payload["primary_tone"] = "danger"
    if ref.anchor:
        idx = labels.index(ref.anchor)
        payload["threshold_index"] = idx
        payload["threshold_label"] = f"{labels[idx]}: {values[idx]:.1f}"
        if ref.zoom:
            payload["start_drawn_index"] = max(0, idx - 1)
            payload["zoom_tail"] = True
        elif idx < len(labels) - 1:
            payload["reveal_through_index"] = idx
    return payload


def _bars_payload(item, date_span: str, beat: Beat | None = None) -> dict:
    s = item.series
    ranked = sorted(zip(s.labels, s.values), key=lambda lv: lv[1])
    hi = ranked[-1][1] if ranked else 0.0
    lo = ranked[0][1] if ranked else 0.0
    items = [
        {"label": lbl, "value": val, "tone": "danger" if val == hi else ("positive" if val == lo else "warning")}
        for lbl, val in zip(s.labels, s.values)
    ]
    text_blob = (
        f"{beat.headline if beat else ''} {beat.narration if beat else ''} {beat.visual_direction if beat else ''}"
    ).lower()
    use_vertical = len(items) in {3, 4, 5} and any(
        kw in text_blob for kw in ("price stack", "top of the", "well above", "vertical", "column")
    )
    payload: dict = {
        "items": items,
        "unit": s.unit or "%",
        "date_span": date_span,
        "axis_subtitle": s.axis_subtitle or (f"{s.title} ({date_span})" if date_span else s.title),
    }
    if use_vertical:
        payload["orientation"] = "vertical"
    return payload


_SHARE_INCLUDE_RE = re.compile(
    r"\b(?:share|frequency|of\s+(?:all\s+)?(?:claims|vehicles|cars|drivers|total|households|policies)|"
    r"out\s+of\s+100|one\s+in\s+\w+|proportion|written\s+off|total[- ]loss\s+frequency)\b",
    re.IGNORECASE,
)
_CHANGE_EXCLUDE_RE = re.compile(
    r"\b(?:rose|rise|rising|climbed|climb|jumped|jump|increase|increased|increases|hike|hiked|hikes|"
    r"surge|surged|spiked|spikes|change|yoy|year[- ]over[- ]year|12[- ]month|twelve[- ]month|"
    r"annualized|cumulative|since|growth|inflation|up\s+\d|down\s+\d)\b",
    re.IGNORECASE,
)


def _is_share_stat(display: str, text: str) -> bool:
    """True only when an unsigned 1-99% stat genuinely represents a share/frequency (never a % change)."""
    s = (display or "").strip()
    if re.match(r"^[+\-−]", s):
        return False
    m = re.match(r"^(\d+(?:\.\d+)?)%$", s)
    if not m:
        return False
    val = float(m.group(1))
    if not (1.0 <= val <= 99.0):
        return False
    return bool(_SHARE_INCLUDE_RE.search(text)) and not bool(_CHANGE_EXCLUDE_RE.search(text))


def _find_matching_series(lead, facts: FactGraph):
    """Find a dossier time-series matching a stat item (for grounded inline sparklines/mini-charts)."""
    ds_low = (lead.dataset_or_date or "").lower()
    ref_low = (lead.ref or "").lower()
    ref_tail = ref_low.split(":", 1)[1] if ":" in ref_low else ref_low
    for s in facts.series:
        if not s.labels or len(s.values) < 2:
            continue
        sid = (s.series_id or "").lower()
        if sid and (sid == ref_tail or sid in ds_low or ref_low.endswith(sid)):
            if len(s.values) >= 3 and all(
                re.fullmatch(r"\d{4}(?:[-/]\d{1,2})?(?:[-/]\d{1,2})?", lbl.strip()) for lbl in s.labels
            ):
                return s
            if not s.rebased_to_100 and (s.unit or "").strip() in {"$B", "$", "%", "USD"}:
                return s
    return None


def bind_storyboard_data_payloads(storyboard: Storyboard, facts: FactGraph) -> Storyboard:
    """Bind each data beat to exactly the dossier data its `Data:` ref names.

    Never falls back to another beat's numbers: a `data_chart` / `stat_callout` beat whose ref is
    missing, unknown, mismatched, or already used up becomes an `editorial_clipping` beat (which
    then shows up as an asset task). Provenance on bound beats is copied from the data item itself.
    """
    inv = build_data_inventory(facts)
    vn = facts.verified_numbers
    default_span = (
        f"{vn.get('start_year', '')}–{vn.get('end_year', '')}"
        if vn.get("start_year") and vn.get("end_year")
        else ""
    )
    uses: dict[str, int] = {}
    shown: set[str] = set()
    updated_beats: list[Beat] = []

    for b in storyboard.beats:
        payload = dict(b.data_payload)
        comp = b.visual_component
        shot = b.shot_type
        update: dict = {}

        if shot in (ShotType.DATA_CHART, ShotType.STAT_CALLOUT):
            ref, items, err = check_beat_ref(shot, b.data_ref, inv)
            if not err:
                cap = MAX_USES_PER_SERIES if ref.kind == "line" else 1
                if ref.key in shown or any(uses.get(r, 0) >= cap for r in ref.refs):
                    err = f"'{ref.key}' already used"
            if err:
                shot = ShotType.EDITORIAL_CLIPPING
                comp = VisualComponentType.EDITORIAL_CLIPPING
                date_span = _extract_beat_date_span(b, facts) or default_span
                payload = _clipping_payload(b, payload, date_span)
                payload["unbound_data_reason"] = err
                update["shot_type"] = shot
            else:
                shown.add(ref.key)
                for r in ref.refs:
                    uses[r] = uses.get(r, 0) + 1
                lead = items[0]
                names = list(dict.fromkeys(it.source_name for it in items if it.source_name))
                src_name = "; ".join(names) or b.source_name
                update.update(
                    source_name=src_name,
                    source_line=f"Source: {src_name}" if src_name else b.source_line,
                    source_url=lead.source_url or b.source_url,
                    dataset_or_date=lead.dataset_or_date or b.dataset_or_date,
                )
                if lead.series is not None:
                    date_span = f"{lead.series.labels[0]}–{lead.series.labels[-1]}"
                else:
                    date_span = _extract_beat_date_span(b.model_copy(update=update), facts) or default_span
                if ref.kind == "line":
                    comp = VisualComponentType.MULTI_SERIES_CHART
                    payload = _line_payload(items, ref, date_span)
                elif ref.kind == "bars":
                    comp = VisualComponentType.RANKED_BAR_BREAKDOWN
                    payload = _bars_payload(lead, date_span, beat=b)
                else:
                    comp = VisualComponentType.STAT_CALLOUT
                    clean_src = names[0].split("(")[0].strip() if names else ""
                    stat_text = f"{lead.label} {b.headline} {b.narration}"
                    payload = {
                        "hero_stat": lead.display,
                        "hero_label": b.headline,
                        "context_label": f"{clean_src} · {date_span}" if clean_src and date_span else (clean_src or date_span),
                        "date_span": date_span,
                        "reveal_stat": lead.display,
                        "reveal_label": b.headline,
                        "reveal_tone": "danger",
                        "stat_kind": "share" if _is_share_stat(lead.display, stat_text) else "value",
                    }
                    matched_s = _find_matching_series(lead, facts)
                    if matched_s is not None:
                        if not matched_s.rebased_to_100 and (matched_s.unit or "").strip() in {"$B", "$", "%", "USD"}:
                            payload["mini_series"] = {
                                "title": matched_s.title,
                                "subtitle": matched_s.axis_subtitle or "",
                                "labels": list(matched_s.labels),
                                "values": list(matched_s.values),
                                "unit": matched_s.unit or "",
                            }
                        else:
                            payload["sparkline_labels"] = list(matched_s.labels)
                            payload["sparkline_values"] = rebase_to_100(matched_s.values)
                            # If narration contrasts the primary series, attach grounded benchmark note
                            primary_s = facts.series[0] if facts.series else None
                            if (
                                primary_s is not None
                                and primary_s.series_id != matched_s.series_id
                                and primary_s.total_pct_change is not None
                                and any(kw in b.narration.lower() for kw in ("yet ", "while ", "never fell", "compared", "versus"))
                            ):
                                sign = "+" if primary_s.total_pct_change >= 0 else ""
                                payload["compare_note"] = {
                                    "label": primary_s.title,
                                    "stat": f"{sign}{primary_s.total_pct_change:.1f}%",
                                    "tone": "danger",
                                }

        elif shot == ShotType.EDITORIAL_CLIPPING:
            comp = VisualComponentType.EDITORIAL_CLIPPING
            payload = _clipping_payload(b, payload, _extract_beat_date_span(b, facts) or default_span)

        elif shot == ShotType.MEDIA_OR_3D_HERO:
            if str(payload.get("custom_component", "")).strip():
                comp = VisualComponentType.CUSTOM_SCENE
            elif comp != VisualComponentType.CUSTOM_SCENE:
                comp = VisualComponentType.MEDIA_OR_3D_HERO
            payload = {
                **{
                    k: v
                    for k, v in payload.items()
                    if k in {"asset_file", "asset_kind", "custom_component", "scene_brief", "unmute_video", "recap_beats", "recap_chips"}
                },
                "caption": b.visual_direction or b.sublabel,
                "date_span": _extract_beat_date_span(b, facts) or default_span,
            }

        update.update(visual_component=comp, data_payload=payload)
        updated_beats.append(b.model_copy(update=update))

    return storyboard.model_copy(update={"beats": updated_beats})


def channel_name_upper(sb: Storyboard) -> str:
    return sb.channel_profile.name.upper()


def compile_storyboard(
    run_id: str,
    facts: FactGraph,
    channel: ChannelProfile,
    llm: LLMProvider,
    producer_note: str = "",
    custom_components: list[str] | None = None,
) -> Storyboard:
    """Deterministic demo compiler kept clean for offline `demo` and unit tests."""
    vn = facts.verified_numbers
    primary_series = facts.series[0]
    bar_series = facts.series[1] if len(facts.series) > 1 else primary_series
    lead = channel.audio.cue_lead_ms

    thumb = ThumbnailSpec(
        headline="THE PAYMENT FREEZE",
        stat_badge=f"{vn.get('primary_pct', '+108.5%')} MONTHLY P&I",
        subtext=f"Mortgage bills vs. wages ({vn.get('start_year', '2019')}–{vn.get('end_year', '2025')})",
        source_line=f"Source: {primary_series.source_name}",
        chart_labels=primary_series.labels,
        chart_values=primary_series.values,
        start_label=f"{vn.get('start_year', '2019')}: {vn.get('primary_start', '$1,219')}",
        end_label=f"{vn.get('end_year', '2025')}: {vn.get('primary_end', '$2,542')}",
        semantic_tone="danger",
    )

    beats = [
        Beat(
            id="b1_hook",
            act="hook",
            chapter_label="01 / THE REAL BILL",
            shot_type=ShotType.STAT_CALLOUT,
            narration=(
                "Median U.S. home prices climbed fifty-four percent since 2019. "
                "That headline misses the steeper bill. "
                "Over those six years, the typical monthly mortgage payment jumped one hundred eight percent."
            ),
            visual_component=VisualComponentType.EDITORIAL_HOOK,
            headline="Sticker prices rose. Monthly payments doubled.",
            sublabel="U.S. single-family housing affordability, 2019–2025",
            source_line=f"Source: {primary_series.source_name}",
            source_name=primary_series.source_name,
            source_url=primary_series.source_url,
            dataset_or_date=primary_series.dataset_or_date,
            visual_direction="Single-focus Print Editorial reveal of +108.5% monthly P&I surge.",
            target_seconds=7.0,
            data_payload={
                "kicker": "HOUSING AFFORDABILITY BRIEF",
                "context_label": "Median Home Price (2019–2025)",
                "context_stat": vn.get("price_pct", "+54.0%"),
                "context_tone": "warning",
                "reveal_label": "Monthly Mortgage Payment (P&I)",
                "reveal_stat": vn.get("primary_pct", "+108.5%"),
                "reveal_tone": "danger",
            },
            cues=[
                CueSpec(id="c1_price", stage=1, trigger_phrase="fifty-four percent", lead_ms=lead, action="show_context", sfx_cue=SfxCue.TICK),
                CueSpec(id="c1_shock", stage=2, trigger_phrase="one hundred eight", lead_ms=lead, action="reveal_shock", sfx_cue=SfxCue.IMPACT),
            ],
            pause_after_ms=480,
        ),
        Beat(
            id="b2_chart",
            act="act2",
            chapter_label="02 / THE TRIGGER",
            shot_type=ShotType.DATA_CHART,
            narration=(
                "Prices alone cannot explain that jump. "
                "Borrowing costs hovered near three percent through 2021, keeping monthly bills steady. "
                "Once mortgage rates broke past six point five percent in 2023, financing costs snapped upward."
            ),
            visual_component=VisualComponentType.MULTI_SERIES_CHART,
            headline="When 6.5% rates broke the payment curve",
            sublabel=primary_series.axis_subtitle,
            source_line=f"Source: {primary_series.source_name}",
            source_name=primary_series.source_name,
            source_url=primary_series.source_url,
            dataset_or_date=primary_series.dataset_or_date,
            visual_direction="Dual-axis FRED payment curve overlaid with 30-year fixed mortgage rate.",
            target_seconds=7.0,
            data_payload={
                "labels": primary_series.labels,
                "values": primary_series.values,
                "unit": primary_series.unit,
                "primary_label": primary_series.title,
                "primary_tone": "danger",
                "secondary_label": primary_series.secondary_label,
                "secondary_unit": primary_series.secondary_unit,
                "secondary_values": primary_series.secondary_values,
                "threshold_label": primary_series.threshold_label,
                "threshold_index": primary_series.threshold_index,
                "shared_axis": primary_series.shared_axis,
                "rebased_to_100": primary_series.rebased_to_100,
                "axis_subtitle": primary_series.axis_subtitle,
            },
            cues=[
                CueSpec(id="c2_flat", stage=1, trigger_phrase="2021", lead_ms=lead, action="draw_baseline", sfx_cue=SfxCue.TICK),
                CueSpec(id="c2_rates", stage=2, trigger_phrase="six point five", lead_ms=lead, action="overlay_secondary", sfx_cue=SfxCue.RISER),
            ],
            pause_after_ms=520,
        ),
        Beat(
            id="b3_bars",
            act="payoff",
            chapter_label="03 / THE DIVERGENCE",
            shot_type=ShotType.DATA_CHART,
            narration=(
                "Stack the six-year shifts together. "
                "Household income grew twenty-three point six percent. "
                "Home prices rose fifty-four percent. "
                "Monthly mortgage payments surged one hundred eight point five percent."
            ),
            visual_component=VisualComponentType.RANKED_BAR_BREAKDOWN,
            headline="Payments outran wages nearly five to one",
            sublabel="Cumulative percentage change from 2019 to 2025",
            source_line=f"Source: {bar_series.source_name}",
            source_name=bar_series.source_name,
            source_url=bar_series.source_url,
            dataset_or_date=bar_series.dataset_or_date,
            visual_direction="Ranked horizontal comparison bars with vertical scale gridlines.",
            target_seconds=7.0,
            data_payload={
                "items": [
                    {"label": bar_series.labels[0], "value": bar_series.values[0], "tone": "positive"},
                    {"label": bar_series.labels[1], "value": bar_series.values[1], "tone": "warning"},
                    {"label": bar_series.labels[2], "value": bar_series.values[2], "tone": "danger"},
                ]
                if len(bar_series.labels) >= 3
                else [
                    {"label": lbl, "value": val, "tone": "danger" if i == len(bar_series.labels) - 1 else "warning"}
                    for i, (lbl, val) in enumerate(zip(bar_series.labels, bar_series.values))
                ],
                "unit": "%",
            },
            cues=[
                CueSpec(id="c3_inc", stage=1, trigger_phrase="Household income", lead_ms=lead, action="reveal_bar_0", sfx_cue=SfxCue.TICK),
                CueSpec(id="c3_pmt", stage=2, trigger_phrase="Monthly mortgage", lead_ms=lead, action="reveal_bar_2", sfx_cue=SfxCue.IMPACT),
            ],
            pause_after_ms=550,
        ),
    ]

    return Storyboard(
        run_id=run_id,
        title="Why US Housing Volume Froze: The 108% Payment Shock",
        topic=facts.topic,
        channel_profile=channel,
        writer_model_used=llm.last_model_used,
        fps=30,
        thumbnail_spec=thumb,
        beats=beats,
    )
