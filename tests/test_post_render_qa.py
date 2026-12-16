"""Post-render QA checks (offline: no ffmpeg, no model calls)."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pytest

from engine.config import EngineSettings
from engine.models import Beat, CueSpec, ShotType, Storyboard, ThumbnailSpec, VisualComponentType, WordTiming
from engine.packaging.hero_direction import _clear_gutter, direct_stills
from engine.qa import frame_review
from engine.qa.frame_review import FrameVerdict, ReviewConfigError, parse_reviewer, review_frames
from engine.qa.post_render import (
    check_component_runs,
    check_duplicate_visuals,
    check_ending_length,
    check_repeated_figures,
    check_repeated_figures_spoken,
    check_repeated_headlines,
    check_repeated_narration,
    check_still_layouts,
)
from engine.router import load_channels

C = VisualComponentType


def _beat(bid, comp, narration="Something new happens here.", payload=None, headline=None, chapter="Ch 1", start=0):
    shot = {
        C.STAT_CALLOUT: ShotType.STAT_CALLOUT,
        C.RANKED_BAR_BREAKDOWN: ShotType.DATA_CHART,
        C.MULTI_SERIES_CHART: ShotType.DATA_CHART,
        C.MEDIA_OR_3D_HERO: ShotType.MEDIA_OR_3D_HERO,
    }.get(comp, ShotType.EDITORIAL_CLIPPING)
    return Beat(id=bid, act="act2", shot_type=shot, narration=narration, visual_component=comp,
                headline=headline or bid, chapter_label=chapter, data_payload=payload or {},
                start_frame=start, duration_frames=150)


def _sb(beats):
    settings = EngineSettings.load()
    macro = {c.slug: c for c in load_channels(settings.channels_dir)}["macro_signal"]
    for i, b in enumerate(beats):
        b.start_frame = i * 150
    return Storyboard(run_id="qa", title="QA", topic="QA", channel_profile=macro,
                      thumbnail_spec=ThumbnailSpec(headline="QA", stat_badge="", subtext=""),
                      beats=beats, fps=30, total_frames=150 * len(beats))


def test_repeated_figures_and_runs_and_headlines() -> None:
    bars = {"items": [{"label": "A", "value": 1.0}, {"label": "B", "value": 2.0}]}
    sb = _sb([
        _beat("b1", C.STAT_CALLOUT, payload={"hero_stat": "+52.6%"}),
        _beat("b2", C.RANKED_BAR_BREAKDOWN, payload=bars),
        _beat("b3", C.STAT_CALLOUT, payload={"hero_stat": "+52.6%"}, headline="Same"),
        _beat("b4", C.RANKED_BAR_BREAKDOWN, payload=bars, headline="Same"),
        _beat("b5", C.EDITORIAL_CLIPPING), _beat("b6", C.EDITORIAL_CLIPPING),
        _beat("b7", C.EDITORIAL_CLIPPING), _beat("b8", C.EDITORIAL_CLIPPING),
    ])
    rep = {f.beat_id: f.message for f in check_repeated_figures(sb)}
    assert set(rep) == {"b3", "b4"} and "b1" in rep["b3"] and "b2" in rep["b4"]
    runs = check_component_runs(sb)
    assert [f.beat_id for f in runs] == ["b5"] and "4 EditorialClipping" in runs[0].message
    assert [f.beat_id for f in check_repeated_headlines(sb)] == ["b4"]


def test_duplicate_visuals_only_compare_picture_beats() -> None:
    sb = _sb([
        _beat("s1", C.STAT_CALLOUT, payload={"hero_stat": "+1%"}),
        _beat("s2", C.STAT_CALLOUT, payload={"hero_stat": "+2%"}),
        _beat("p1", C.EDITORIAL_CLIPPING), _beat("p2", C.MEDIA_OR_3D_HERO), _beat("p3", C.EDITORIAL_CLIPPING),
    ])
    same = np.zeros(256, bool)
    other = np.ones(256, bool)
    hashes = {"s1": same, "s2": same, "p1": same, "p2": other, "p3": same.copy()}
    dups = check_duplicate_visuals(sb, hashes)
    # Stat cards share a layout, so identical pixels there are not flagged; p3 repeats p1.
    assert [(f.beat_id, "p1" in f.message) for f in dups] == [("p3", True)]


def _still(bid, headline, phrase, at):
    b = _beat(bid, C.MEDIA_OR_3D_HERO, phrase, {"asset_kind": "image", "asset_file": f"{bid}.png"},
              headline=headline)
    b.cues = [CueSpec(id=bid + "cue", stage=1, trigger_phrase=phrase, resolved_frame=at)]
    b.words = [WordTiming(word=w, start_ms=0, end_ms=0, start_frame=at + i * 10, end_frame=at + i * 10 + 8)
               for i, w in enumerate(phrase.split())]
    return b


def test_stills_follow_words_across_edits_and_holds():
    first = _still("a", "Folded Flat", "folded flat and packed away", 136)
    first.start_frame = 100
    plan = direct_stills([first], 30)[0].data_payload["hero_direction"]
    assert (plan["layout"], plan["hit"], plan["second"]) == ("duet", 32, 62)
    assert plan["right"] == "packed away"
    assert "hero_direction" not in first.data_payload
    assert first.cues[0].resolved_frame == 136

    sb = _sb([_still("a", "One", "early start", 12), _still("h", "Two", "new point", 174),
              _still("b", "Three", "another idea", 346)])
    sb.beats[0].duration_frames = 300
    sb.beats[1].data_payload["held"] = True
    assert [f.beat_id for f in check_still_layouts(sb)] == ["b"]
    sb.beats = direct_stills(sb.beats, 30)
    assert sb.beats[0].data_payload["hero_direction"]["accents"][-1]["at"] == 170
    assert "hero_direction" not in sb.beats[1].data_payload
    assert not check_still_layouts(sb)
    sb.beats[2].data_payload["hero_direction"]["layout"] = sb.beats[0].data_payload["hero_direction"]["layout"]
    assert [f.severity for f in check_still_layouts(sb)] == ["fail"]


def test_still_plan_is_bounded_and_preserves_numbers_and_video():
    a = _still("a", "A change", "from 12 to 24", 146)
    a.cues.append(CueSpec(id="bad", stage=2, trigger_phrase="unsupported 88%"))
    video = _still("v", "Film", "motion", 30)
    video.data_payload["asset_kind"] = "video"
    a2, v2 = direct_stills([a, video], 30)
    plan = a2.data_payload["hero_direction"]
    assert plan["hit"] == 130
    assert [x["text"] for x in plan["accents"]] == ["from 12 to 24"]
    assert video is v2


def test_split_requires_clear_paper_between_two_subjects(monkeypatch):
    from types import SimpleNamespace

    image = np.full((180, 320), 240, np.uint8)
    monkeypatch.setattr("engine.packaging.hero_direction.subprocess.run",
                        lambda *args, **kwargs: SimpleNamespace(stdout=image.tobytes()))
    assert not _clear_gutter(Path("blank.png"))
    image[30:130, 54:133] = image[20:125, 185:250] = 50
    bridge = _still("a", "From Garden to Kitchen", "enters the kitchen", 64)
    assert direct_stills([bridge], 30, Path("."))[0].data_payload["hero_direction"]["split"]
    image[40:130, 130:195] = 50
    assert not direct_stills([bridge], 30, Path("."))[0].data_payload["hero_direction"]["split"]


def test_render_qa_uses_exported_layouts_even_after_a_new_preview(tmp_path, monkeypatch):
    from engine.qa import runner

    sb = _sb([_still("a", "One", "first", 12), _still("b", "Two", "second", 188)])
    final = tmp_path / "final"
    final.mkdir()
    (final / "video_16x9.props.json").write_text(sb.model_dump_json(), encoding="utf-8")
    (final / "video_16x9.mp4").touch()
    sb.beats = direct_stills(sb.beats, 30)
    (tmp_path / "main_props.json").write_text(sb.model_dump_json(), encoding="utf-8")
    monkeypatch.setattr(runner, "extract_beat_frames", lambda *args: {})
    report, _ = runner.run_post_render_qa(EngineSettings.load(), tmp_path, reviewer="off")
    assert report.failed and any(f.check == "repeated_still_layout" for f in report.findings)


def test_still_geometry_tracks_renderer_and_excludes_blank_margins():
    import re
    from engine.qa.still_checks import PRINT_SLOTS, SLOTS, art_share

    src = (Path(__file__).parents[1] / "renderer/src/components/StillHero.tsx").read_text(encoding="utf-8")
    rects = re.findall(r"(?:(\w+) \? |: )box\(\d+, \d+, (\d+), (\d+)\)", src.split("const rect = ")[1].split(";")[0])
    assert {name or "plate": (int(w), int(h)) for name, w, h in rects} == {
        k: v for k, v in SLOTS.items() if k != "lower third" and k not in PRINT_SLOTS}
    for layout, (x, y, w, h) in PRINT_SLOTS.items():
        assert SLOTS[layout] == (w, h)
        assert 0 <= x < x+w <= 1920 and 0 <= y < y+h <= 1080
    image = np.full((180, 320), 240, np.uint8)
    assert art_share(image, "spread") == 0
    image[45:135, 80:240] = 50
    assert .10 < art_share(image, "spread") < .12
    assert art_share(image, "lower third") == pytest.approx(.25)


def test_still_copy_requires_visible_text_and_timed_words(tmp_path):
    from engine.qa.still_checks import check_stills
    from engine.qa.beat_check import clip_range

    phrase = "the river reaches the sea before sunset"
    b = _still("a", "Flow", phrase, 48)
    sb = _sb([b])
    sb.beats = direct_stills(sb.beats, 30)
    def copies():
        return [f for f in check_stills(sb, tmp_path) if f.check == "spoken_copy"]
    # The new full print never displays the cue. Check the original captioned
    # layout too, including the copied text that motivated the rule.
    assert not copies()
    sb.beats[0].data_payload["hero_direction"]["layout"] = "plate"
    assert len(copies()) == 1
    start, end, frame = clip_range(sb.beats[0], 30, copies())
    assert 0 <= start <= frame <= end < 150 and end - start + 1 == 120
    accent = sb.beats[0].data_payload["hero_direction"]["accents"][0]
    accent["echo"] = True
    assert not copies()
    accent["echo"] = False
    accent["text"] = "the river reaches the sea"
    assert not copies()
    accent["text"] = phrase
    sb.beats[0].words = [w.model_copy(update={"start_frame": 200, "end_frame": 206}) for w in b.words]
    assert not copies()


def test_art_retention_and_floor_are_independent(tmp_path, monkeypatch):
    from engine.qa import still_checks
    sb = _sb([_still("a", "One", "brief", 12)])
    (tmp_path / "a.png").touch()
    monkeypatch.setattr("engine.qa.post_render._gray", lambda *args: np.ones((1, 1)))

    def failures(current, previous):
        monkeypatch.setattr(still_checks, "art_share", lambda *args: current)
        areas = {}
        findings = still_checks.check_stills(sb, tmp_path, baseline={"a": previous}, measurements=areas)
        assert areas == {"a": current}
        return {f.check for f in findings if f.severity == "fail"}

    assert failures(.4, .5) == set()
    assert failures(.39, .5) == {"art_shrink"}
    assert failures(.25, .25) == set()
    assert failures(.24, .25) == {"small_art"}
    assert failures(.24, .5) == {"small_art", "art_shrink"}


def test_family_crosses_layout_names_and_holds_but_not_visible_cuts(tmp_path):
    from engine.qa.still_checks import check_stills
    sb = _sb([_still(str(i), "Title", "brief", 0) for i in range(6)])
    for b, layout in zip(sb.beats, ["spread", "pair", "plate", "recap", "bridge", "lower third"]):
        b.data_payload["hero_direction"] = {"layout": layout, "accents": []}
    sb.beats[1].data_payload["held"] = True
    def families():
        return [(f.check, f.severity, f.beat_id) for f in check_stills(sb, tmp_path)
                if f.check.startswith("family_")]
    assert families() == [("family_run", "fail", "3"), ("family_share", "warn", "0")]
    sb.beats[1].data_payload = {"asset_kind": "video"}
    assert families() == [("family_share", "warn", "0")]
    sb.beats[3].data_payload["hero_direction"]["layout"] = "pair"
    assert families() == []  # two families at exactly 40%


def test_layout_window_counts_separated_stills_and_expires(tmp_path):
    from engine.qa.still_checks import check_stills
    beats = [_still(str(i), "Title", "brief", 0) for i in range(5)]
    beats[1].data_payload["held"] = True
    beats[3].data_payload["asset_kind"] = "video"
    sb = _sb(beats)
    def repeats():
        return [f.beat_id for f in check_stills(sb, tmp_path) if f.check == "layout_window"]
    sb.beats[-1].start_frame = 60 * sb.fps - 1
    assert repeats() == ["4"]
    sb.beats[-1].start_frame += 1
    assert not repeats()


def test_repeated_narration_and_spoken_figures() -> None:
    sb = _sb([
        _beat("b1", C.EDITORIAL_CLIPPING, "Insurers lost $4.9 billion in one year."),
        _beat("b2", C.EDITORIAL_CLIPPING, "Over several years losses topped $10 billion."),
        _beat("b3", C.EDITORIAL_CLIPPING, "Something unrelated about repair shops."),
        _beat("b4", C.EDITORIAL_CLIPPING, "From a $4.9 billion loss to over $10 billion overall."),
        _beat("b5", C.EDITORIAL_CLIPPING, "Insurers lost $4.9 billion in one year, again."),
        _beat("b6", C.EDITORIAL_CLIPPING, "In 2019 and 2026 nothing repeats as a figure."),
    ])
    spoken = {f.beat_id: f.message for f in check_repeated_figures_spoken(sb)}
    assert "10" in spoken["b4"] and "4.9" in spoken["b4"]
    assert "third time" in spoken["b5"]
    assert "b6" not in spoken  # bare years are not figures
    assert [f.beat_id for f in check_repeated_narration(sb)] == ["b5"]


def test_long_final_chapter_is_flagged() -> None:
    beats = [_beat(f"b{i}", C.EDITORIAL_CLIPPING, chapter="Ch 1") for i in range(3)]
    beats += [_beat(f"e{i}", C.EDITORIAL_CLIPPING, chapter="Ending") for i in range(12)]  # 12 x 5 s = 60 s
    out = check_ending_length(_sb(beats))
    assert out and out[0].beat_id == "e0" and "60s" in out[0].message
    assert check_ending_length(_sb(beats[:3] + beats[3:6])) == []


def test_parse_reviewer() -> None:
    assert parse_reviewer("off") == ("off", "")
    assert parse_reviewer("") == ("off", "")
    assert parse_reviewer("ollama:qwen3.8:27b") == ("ollama", "qwen3.8:27b")
    assert parse_reviewer("gemini") == ("gemini", "")
    with pytest.raises(ReviewConfigError):
        parse_reviewer("ollama")
    with pytest.raises(ReviewConfigError):
        parse_reviewer("llava")


def test_frame_review_maps_verdicts_and_skips_data_beats(tmp_path: Path, monkeypatch) -> None:
    sb = _sb([
        _beat("c1", C.EDITORIAL_CLIPPING), _beat("c2", C.EDITORIAL_CLIPPING),
        _beat("s1", C.STAT_CALLOUT, payload={"hero_stat": "+1%"}), _beat("h1", C.MEDIA_OR_3D_HERO),
    ])
    frames = {}
    for b in sb.beats:
        frames[b.id] = tmp_path / f"{b.id}.jpg"
        frames[b.id].write_bytes(b"jpg")
    verdicts = {
        "c1": FrameVerdict(match="mismatch", reason="about repairs"),
        "c2": FrameVerdict(match="match", contradicts_narration=True, reason="says improvement"),
        "h1": FrameVerdict(match="partial", text_cut_off=True, reason="loose"),
    }
    asked = []

    def fake_ask(host, model, prompt, image):
        bid = Path(image).stem
        asked.append(bid)
        return verdicts[bid]

    monkeypatch.setattr(frame_review, "_ask_ollama", fake_ask)
    findings, label = review_frames(EngineSettings.load(), sb, frames, "ollama:test-model")
    assert label == "ollama:test-model" and asked == ["c1", "c2", "h1"]
    got = {(f.beat_id, f.check, f.severity) for f in findings}
    assert got == {("c1", "frame_mismatch", "fail"), ("c2", "frame_contradicts", "fail"),
                   ("h1", "frame_partial", "warn"), ("h1", "frame_text_cut_off", "fail")}
    assert review_frames(EngineSettings.load(), sb, frames, "off") == ([], "")
