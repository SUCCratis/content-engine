"""Offline tests for thumbnail art, beat art and the viewer review (no image or LLM calls)."""

from pathlib import Path

import pytest

from engine.models import ChannelProfile, ChannelRouting, ChannelViewerReview, ThumbnailConcept
from engine.narrative.script_io import _short_headline
from engine.packaging.beat_art import beat_art_prompt
from engine.packaging.thumbnail import NO_TEXT, art_prompt, clean_visual
from engine.qa.viewer_review import build_prompt, known_issues, parse_verdict


def _channel(**kw) -> ChannelProfile:
    return ChannelProfile(slug="c", name="C", tagline="t", editorial_lens="l", tone="t", target_audience="a",
                          routing=ChannelRouting(anchor_topics=["x"]), **kw)


def test_clean_visual_drops_hex_figures_quotes_and_outlet_styles():
    out = clean_visual('Ink `#1A1918` on #F4F1EA paper, a 52.6% stamp reading "TOTALED", FT-style collage')
    assert "#" not in out and "52.6" not in out and "TOTALED" not in out and "FT" not in out
    assert "paper" in out and "collage" in out


def test_art_prompts_ban_text_and_use_theme():
    ch = _channel()
    tc = ThumbnailConcept(concept_name="n", focal_visual="a dented bumper", text_overlay="X", curiosity_gap="g",
                          why_it_works="w")
    p = art_prompt(tc, ch)
    assert NO_TEXT in p and ch.theme.bg in p and "left 40%" in p
    b = beat_art_prompt("a gavel on a fender", "Payouts keep rising.", ch)
    assert NO_TEXT in b and "Payouts keep rising." in b


def test_short_headline_never_cuts_a_number():
    assert _short_headline("Why US Auto Insurance Surged 52.6% (And Why It Won't Drop)") == "WHY US AUTO INSURANCE SURGED"


def test_viewer_prompt_fills_channel_niche_and_references():
    ch = _channel(viewer_review=ChannelViewerReview(niche="finance/macro", reference_channels=["A", "B"]))
    p = build_prompt(ch, "Title", ["0:30 b05 (fail): repeat"])
    assert "skeptical finance/macro viewer" in p and "(e.g., A, B)" in p
    assert "VERDICT: [SHIP / REVISE / SCRAP]" in p and "0:30 b05 (fail): repeat" in p


@pytest.mark.parametrize("text,want", [("1. VERDICT: REVISE", "REVISE"), ("**VERDICT:** [SHIP]", "SHIP"), ("none", "UNKNOWN")])
def test_parse_verdict(text, want):
    assert parse_verdict(text) == want


def test_known_issues_reads_qa_table(tmp_path: Path):
    (tmp_path / "06_qa_report.md").write_text(
        "| Time | Beat | Check | Severity | Finding |\n|---|---|---|---|---|\n"
        "| 0:30 | b05 | repeated_figure | fail | same data |\n| 0:40 | b06 | x | info | fine |\n",
        encoding="utf-8",
    )
    assert known_issues(tmp_path) == ["0:30 b05 (fail): same data"]


def test_shot_mix_flags_overused_shot_and_reused_scene():
    from engine.models import Beat, ShotType, Storyboard, ThumbnailSpec, VisualComponentType
    from engine.narrative.linter import validate_shot_mix

    def beat(i, shot, comp, payload=None):
        return Beat(id=f"b{i:02d}", act="act1", shot_type=shot, narration="x", visual_component=comp,
                    headline="h", data_payload=payload or {})

    beats = [beat(i, ShotType.EDITORIAL_CLIPPING, VisualComponentType.EDITORIAL_CLIPPING) for i in range(8)]
    beats += [beat(8 + i, ShotType.MEDIA_OR_3D_HERO, VisualComponentType.CUSTOM_SCENE, {"custom_component": "Flow"})
              for i in range(2)]
    beats += [beat(10 + i, ShotType.DATA_CHART, VisualComponentType.MULTI_SERIES_CHART) for i in range(4)]
    sb = Storyboard(run_id="r", title="t", topic="t", channel_profile=_channel(), beats=beats,
                    thumbnail_spec=ThumbnailSpec(headline="h", stat_badge="", subtext=""))
    errs = validate_shot_mix(sb)
    assert any("editorial_clipping" in e for e in errs)
    assert any("Custom scene 'Flow'" in e for e in errs)


def test_scene_brief_round_trips_through_script_md(tmp_path: Path):
    from engine.config import EngineSettings
    from engine.models import Beat, FactGraph, ShotType, Storyboard, ThumbnailSpec, VisualComponentType
    from engine.narrative.script_io import parse_script_md_strict, write_script_md
    from engine.router import load_channels

    macro = {c.slug: c for c in load_channels(EngineSettings.load().channels_dir)}["macro_signal"]
    beat = Beat(id="b01_flow", act="hook", shot_type=ShotType.MEDIA_OR_3D_HERO, narration="Money moves.",
                visual_component=VisualComponentType.CUSTOM_SCENE, headline="H",
                data_payload={"custom_component": "MoneyFlow", "scene_brief": "Coins slide left on 'moves'."})
    sb = Storyboard(run_id="rt", title="T", topic="T", channel_profile=macro, beats=[beat],
                    thumbnail_spec=ThumbnailSpec(headline="T", stat_badge="", subtext=""))
    path = write_script_md(sb, tmp_path / "03_script.md")
    assert "SceneBrief: Coins slide left" in path.read_text(encoding="utf-8")
    parsed, _ = parse_script_md_strict(path, FactGraph(topic="T", hook_thesis="T", facts=[]), macro, "rt", existing=sb)
    b = parsed.beats[0]
    assert b.data_payload["custom_component"] == "MoneyFlow"
    assert b.data_payload["scene_brief"] == "Coins slide left on 'moves'."
    assert "SceneBrief" not in b.narration


def test_sfx_budget_keeps_chapter_turns_key_beats_and_ends():
    from engine.models import Beat, CueSpec, ShotType, SfxCue, VisualComponentType
    from engine.packaging.render_bridge import apply_sfx_budget

    def beat(i, chapter, voice=""):
        return Beat(id=f"b{i}", act="act1", shot_type=ShotType.DATA_CHART, narration="x", headline="h",
                    visual_component=VisualComponentType.MULTI_SERIES_CHART, chapter_label=f"Chapter {chapter} — N",
                    voice=voice, cues=[CueSpec(id=f"c{i}", stage=1, trigger_phrase="x", sfx_cue=SfxCue.TICK)])

    beats = [beat(0, 1), beat(1, 1), beat(2, 1, voice="key"), beat(3, 2), beat(4, 2), beat(5, 2)]
    kept = [b.id for b in apply_sfx_budget(beats) if b.cues[0].sfx_cue]
    assert kept == ["b0", "b2", "b3", "b5"]


def test_stat_ledger_and_overlap_clamp():
    from engine.models import Beat
    from engine.packaging.render_bridge import apply_stat_ledger, clamp_beat_overlaps

    def beat(i, shot, comp, stat=None, chapter="Chapter 1 — A", start=0, dur=30):
        return Beat.model_validate({
            "id": f"b{i}", "act": "act1", "shot_type": shot, "visual_component": comp,
            "chapter_label": chapter, "headline": f"H{i}", "narration": "x",
            "data_payload": {"hero_stat": stat, "date_span": "2024"} if stat else {},
            "start_frame": start, "duration_frames": dur,
        })
    beats = [beat(0, "stat_callout", "StatCallout", "14.4%"), beat(1, "media_or_3d_hero", "MediaOr3DHero"),
             beat(2, "stat_callout", "StatCallout", "12.8%"), beat(3, "stat_callout", "StatCallout", "55%", chapter="Chapter 2 — B")]
    out = apply_stat_ledger(beats)
    assert "ledger" not in out[0].data_payload
    assert out[2].data_payload["ledger"] == [{"stat": "14.4%", "label": "H0", "date": "2024", "source": ""}]
    assert out[2].data_payload["row_label"] == "H2"
    assert "ledger" not in out[3].data_payload  # new chapter starts fresh

    seq = [beat(0, "media_or_3d_hero", "MediaOr3DHero", start=0, dur=31), beat(1, "media_or_3d_hero", "MediaOr3DHero", start=30, dur=30)]
    fixed = clamp_beat_overlaps(seq)
    assert fixed[0].duration_frames == 30 and fixed[1].duration_frames == 30


def test_ledger_rows_name_their_own_source_and_drop_their_own_figure():
    from engine.packaging.render_bridge import ledger_row_label, ledger_row_source

    assert ledger_row_label("Average Commercial Claim Hits $31,537", "2025") == "Average Commercial Claim"
    assert ledger_row_label("Annualized Spikes Hit 22.6% in April 2024", "April 2024") == "Annualized Spikes"
    assert ledger_row_label("A 55% Average Climb Since 2020", "2025–2026") == "Average Climb Since 2020"
    assert ledger_row_label("$4.9 Billion in Commercial Underwriting Losses", "2024") == "Commercial Underwriting Losses"
    # No figure in the headline: unchanged (years are not figures).
    assert ledger_row_label("Personal Auto Rates Jumped in 2023", "2023") == "Personal Auto Rates Jumped in 2023"
    assert ledger_row_source("U.S. Bureau of Labor Statistics (BLS)") == "U.S. Bureau of Labor Statistics"
    assert ledger_row_source("Source: Risk & Insurance; Captive.com") == "Risk & Insurance"


def test_stat_ledger_keeps_only_the_previous_figure_with_its_own_source():
    from engine.models import Beat
    from engine.packaging.render_bridge import apply_stat_ledger

    def beat(i, stat, src):
        return Beat.model_validate({
            "id": f"b{i}", "act": "act1", "shot_type": "stat_callout", "visual_component": "StatCallout",
            "chapter_label": "Chapter 1 — A", "headline": f"Thing {i} hits {stat}", "narration": "x",
            "source_name": src, "data_payload": {"hero_stat": stat, "date_span": "2024"},
        })
    out = apply_stat_ledger([beat(0, "14.4%", "Risk & Insurance"), beat(1, "12.8%", "Triple-I"), beat(2, "22.6%", "BLS (BLS)")])
    assert [r["stat"] for r in out[2].data_payload["ledger"]] == ["12.8%"]
    assert out[2].data_payload["ledger"][0]["source"] == "Triple-I"
    assert out[2].data_payload["row_source"] == "BLS"
    assert "14.4%" not in out[2].data_payload["row_label"]


def test_lint_flags_point_zero_numbers():
    import re
    from engine.narrative.linter import _TRAILING_ZERO_DECIMAL
    assert _TRAILING_ZERO_DECIMAL.search("costs jumped 54.0 percent")
    assert not _TRAILING_ZERO_DECIMAL.search("rose 22.6 percent and 10.05 points")
    assert not _TRAILING_ZERO_DECIMAL.search("54 percent")


def test_pause_planning_varies_gaps_by_script_structure():
    from engine.audio.pacing import (
        CHAPTER_TURN_MS, INSIDE_THOUGHT_MS, ORDINARY_MS, ORDINARY_WOBBLE_MS, plan_pauses,
    )
    from engine.models import Beat

    def beat(i, text, chapter="Chapter 1 — A", shot="media_or_3d_hero", voice="", act="act1"):
        return Beat.model_validate({
            "id": f"b{i}", "act": act, "shot_type": shot, "visual_component": "MediaOr3DHero",
            "chapter_label": chapter, "headline": "h", "narration": text, "voice": voice, "pause_after_ms": 350,
        })
    beats = [
        beat(0, "A plain line.", act="hook"),
        beat(1, "Another plain line."),
        beat(2, "That carries on the thought."),
        beat(3, "A stat lands here.", shot="stat_callout"),
        beat(4, "Does this hang?"),
        beat(5, "Last line of the chapter."),
        beat(6, "A new chapter begins.", chapter="Chapter 2 — B"),
    ]
    pauses = [b.pause_after_ms for b in plan_pauses(beats)]
    assert pauses[0] > ORDINARY_MS + ORDINARY_WOBBLE_MS  # the hook lands
    assert pauses[1] == INSIDE_THOUGHT_MS  # next beat opens with "That"
    assert pauses[3] > ORDINARY_MS + ORDINARY_WOBBLE_MS  # after a stat card
    assert pauses[4] > ORDINARY_MS + ORDINARY_WOBBLE_MS  # after a question
    assert pauses[5] == CHAPTER_TURN_MS
    assert pauses[6] == 350  # last beat keeps its own
    assert plan_pauses(beats) == plan_pauses(beats)  # steady: same input, same gaps
    assert len(set(pauses[:6])) >= 4  # not uniform


def test_is_share_stat_never_marks_rate_increases_as_share():
    from engine.narrative.compiler import _is_share_stat

    assert _is_share_stat("23.1%", "Record Total Loss Frequency — 23.1 percent of damaged cars") is True
    assert _is_share_stat("14.4%", "Personal auto premiums rose 14.4 percent in 2023") is False
    assert _is_share_stat("12.8%", "Personal auto rates climbed another 12.8 percent in 2024") is False
    assert _is_share_stat("22.6%", "Motor vehicle insurance prices up 22.6 percent over twelve months") is False
    assert _is_share_stat("55%", "Average rate climb since February 2020 at 55 percent") is False
    assert _is_share_stat("+54.0%", "Repair costs jumped 54 percent") is False


def test_distinct_consecutive_custom_scenes_preserved_and_counted_separately():
    from engine.models import Beat, ChannelProfile, Storyboard, ThumbnailSpec, VisualComponentType
    from engine.narrative.critic import audit_and_repair_storyboard
    from engine.narrative.linter import validate_shot_mix

    ch = _channel()
    beats = []
    for i in range(12):
        is_custom = i in (2, 3, 4, 5)
        beats.append(
            Beat.model_validate(
                {
                    "id": f"b{i}",
                    "act": "act1",
                    "shot_type": "media_or_3d_hero" if i < 8 else "data_chart",
                    "visual_component": "CustomScene" if is_custom else ("MediaOr3DHero" if i < 8 else "MultiSeriesChart"),
                    "headline": f"H{i}",
                    "narration": f"Line {i} explains a mechanism clearly.",
                    "data_payload": {"custom_component": f"Scene{i}"} if is_custom else {},
                }
            )
        )
    sb = Storyboard(
        run_id="t",
        title="T",
        topic="T",
        channel_profile=ch,
        thumbnail_spec=ThumbnailSpec(headline="H", subtext="", visual_brief="V", stat_badge=""),
        beats=beats,
    )
    # 4 custom scenes + 4 heroes + 4 charts -> each <= 33% (under 45% cap)
    assert validate_shot_mix(sb) == []
    repaired = audit_and_repair_storyboard(sb, hard_fail=False)
    for i in (2, 3, 4, 5):
        assert repaired.beats[i].visual_component == VisualComponentType.CUSTOM_SCENE
