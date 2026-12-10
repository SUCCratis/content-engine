"""Offline tests for the recording studio: converter cache, delivery metrics, take storage."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pytest

from engine.audio.s2s import SpeechToSpeechConverter, convert_cached
from engine.audio.word_aligner import AsrWord
from engine.studio.notes import analyze_take, format_notes, script_diff, write_wav_mono
from engine.studio.takes import TakeStore

SR = 16000


def _tone(seconds: float, hz: float = 140.0, amp: float = 0.3, vibrato: float = 0.0) -> np.ndarray:
    t = np.arange(int(seconds * SR)) / SR
    f = hz * (1 + vibrato * np.sin(2 * np.pi * 0.7 * t))
    return (amp * np.sin(2 * np.pi * np.cumsum(f) / SR)).astype(np.float32)


class CountingConverter(SpeechToSpeechConverter):
    name = "fake"
    output_suffix = ".wav"

    def __init__(self) -> None:
        self.calls = 0

    def cache_id(self) -> str:
        return "fake|v1"

    def convert(self, take_path: Path, out_path: Path) -> None:
        self.calls += 1
        out_path.write_bytes(take_path.read_bytes())


def test_converter_cache_reconverts_only_changed_take(tmp_path: Path) -> None:
    a, b = tmp_path / "a.wav", tmp_path / "b.wav"
    write_wav_mono(a, _tone(0.5), SR)
    write_wav_mono(b, _tone(0.5, hz=200), SR)
    conv = CountingConverter()
    cache = tmp_path / "cache"
    out_a = convert_cached(conv, a, cache)
    convert_cached(conv, b, cache)
    assert conv.calls == 2
    assert convert_cached(conv, a, cache) == out_a
    assert conv.calls == 2  # same bytes -> cached
    write_wav_mono(a, _tone(0.6), SR)  # re-recorded
    assert convert_cached(conv, a, cache) != out_a
    assert conv.calls == 3


def test_script_diff_finds_missed_swapped_and_fillers() -> None:
    asr = [AsrWord(w, i * 300, i * 300 + 250) for i, w in enumerate(
        "uh rates rose twenty two point six percent in may".split())]
    missed, extra, swapped, fillers = script_diff("Rates rose 22.6% annualized in April.", asr)
    assert "annualized" in missed
    assert ("may", "April") in swapped
    assert fillers == ["uh"]


def test_metrics_pace_clipping_and_notes(tmp_path: Path) -> None:
    p = tmp_path / "take.wav"
    x = np.concatenate([np.zeros(SR // 5, np.float32), _tone(2.0, amp=1.2), np.zeros(SR // 5, np.float32)])
    write_wav_mono(p, x, SR)
    text = " ".join(["word"] * 10)  # 10 words in ~2 s -> ~300 wpm
    m = analyze_take(p, text, target_seconds=4.0)
    assert m.wpm and 250 < m.wpm < 350
    assert m.target_wpm == 150.0
    assert m.clip_ratio > 0
    lines = format_notes(m)
    assert 1 <= len(lines) <= 2
    joined = " ".join(lines)
    assert "Clipping" in joined and "Fast" in joined
    assert m.pitch_std_st is not None and m.pitch_std_st < 1.6  # steady tone = monotone


def test_take_store_keep_history_and_stale(tmp_path: Path) -> None:
    store = TakeStore(tmp_path / "ep")
    src = tmp_path / "t.wav"
    write_wav_mono(src, _tone(0.3), SR)
    assert store.status("b01", "Hello there.") == "missing"
    store.save_pending("b01", src, {"wpm": 150, "duration_ms": 300})
    assert store.has_pending("b01")
    store.keep("b01", "Hello there.")
    assert store.status("b01", "Hello there.") == "kept"
    assert store.status("b01", "Hello again.") == "stale"
    store.save_pending("b01", src, {"wpm": 170})
    store.keep("b01", "Hello there.")
    assert len(list(store.history_dir.glob("b01.*.wav"))) == 1
    avg, n = store.speaker_avg_wpm()
    assert n == 1 and avg == 170
    # A new store over the same folder resumes the same state.
    assert TakeStore(tmp_path / "ep").status("b01", "Hello there.") == "kept"
    with pytest.raises(ValueError):
        store.kept_path("../evil")
