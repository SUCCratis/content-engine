"""Post-render QA checks (offline: no ffmpeg, no model calls)."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pytest

from engine.config import EngineSettings
from engine.models import Beat, ShotType, Storyboard, ThumbnailSpec, VisualComponentType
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
)
from engine.router import load_channels

C = VisualComponentType


def _beat(bid, comp, narration="Something new happens here.", payload=None, headline=None, chapter="Ch 1", start=0):
    shot = {
        C.STAT_CALLOUT: ShotType.STAT_CALLOUT,
        C.RANKED_BAR_BREAKDOWN: ShotType.DATA_CHART,
        C.MULTI_SERIES_CHART: ShotType.DATA_CHART,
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
