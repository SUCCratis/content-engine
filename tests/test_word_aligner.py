"""Offline tests for word alignment (no Whisper model: ASR output is hand-built)."""

from __future__ import annotations

import json
import shutil
from pathlib import Path

import pytest

from engine.audio.base import AudioProvider, SynthesizedBeat
from engine.audio.timeline import synthesize_beat_cached
from engine.audio.word_aligner import AsrWord, align_script_words, spoken_tokens
from engine.models import ChannelAudio, WordTiming


def test_spoken_tokens_normalises_numbers_and_symbols() -> None:
    assert spoken_tokens("22.6%") == ["twenty", "two", "point", "six", "percent"]
    assert spoken_tokens("$1,200") == ["one", "thousand", "two", "hundred"]
    assert spoken_tokens("2024,") == ["twenty", "twenty", "four"]
    assert spoken_tokens("Insurers") == ["insurers"]


def test_keeps_script_tokens_with_measured_times() -> None:
    text = "Rates rose 22.6% in April."
    asr = [
        AsrWord("Rates", 100, 400),
        AsrWord("rose", 400, 700),
        AsrWord("twenty-two", 800, 1300),
        AsrWord("point", 1300, 1500),
        AsrWord("six", 1500, 1700),
        AsrWord("percent", 1700, 2200),
        AsrWord("in", 2300, 2400),
        AsrWord("April.", 2400, 2900),
    ]
    words = align_script_words(text, asr, duration_ms=3000)
    assert words is not None
    assert [w.word for w in words] == text.split()
    by_word = {w.word: w for w in words}
    assert (by_word["Rates"].start_ms, by_word["Rates"].end_ms) == (100, 400)
    # One script word spoken as several ASR words spans all of them.
    assert (by_word["22.6%"].start_ms, by_word["22.6%"].end_ms) == (800, 2200)
    assert by_word["April."].end_ms == 2900


def test_missed_words_are_interpolated_between_neighbours() -> None:
    text = "the hidden bill behind your renewal"
    asr = [
        AsrWord("the", 0, 200),
        AsrWord("hidden", 200, 600),
        # "bill behind" not recognised
        AsrWord("your", 1400, 1600),
        AsrWord("renewal", 1600, 2200),
    ]
    words = align_script_words(text, asr, duration_ms=2300)
    assert words is not None
    bill, behind = words[2], words[3]
    assert 600 <= bill.start_ms < behind.start_ms < 1400
    assert behind.end_ms <= 1400
    starts = [w.start_ms for w in words]
    assert starts == sorted(starts)


def test_returns_none_when_transcript_does_not_match() -> None:
    asr = [AsrWord("completely", 0, 500), AsrWord("different", 500, 900), AsrWord("words", 900, 1200)]
    assert align_script_words("Insurance premiums rose sharply this year.", asr, 1500) is None
    assert align_script_words("Some text here.", [], 1500) is None


def _silent_mp3(path: Path) -> None:
    import subprocess

    subprocess.run(
        ["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", "anullsrc=r=24000:cl=mono",
         "-t", "1", str(path)],
        check=True,
    )


class _CountingAligner:
    def __init__(self) -> None:
        self.calls = 0

    def align(self, text, audio_path, duration_ms):
        self.calls += 1
        return [WordTiming(word=w, start_ms=i * 100, end_ms=i * 100 + 90) for i, w in enumerate(text.split())]


class _FakeTTS(AudioProvider):
    name = "gemini_tts"

    def __init__(self) -> None:
        self.tts_calls = 0

    def synthesize_beat(self, text, output_path, channel_audio):
        self.tts_calls += 1
        _silent_mp3(output_path)
        words, source, dur = self.timed_words(text, output_path, 1000)
        return SynthesizedBeat(output_path, dur, words, source)


@pytest.mark.skipif(shutil.which("ffmpeg") is None, reason="ffmpeg required")
def test_cache_realigns_estimated_clips_without_new_tts(tmp_path: Path) -> None:
    text = "Premiums rose again."
    audio = ChannelAudio()
    cache = tmp_path / "cache"

    # First run without an aligner: clip cached with proportional timing.
    plain = _FakeTTS()
    first = synthesize_beat_cached(plain, text, tmp_path / "b1.mp3", audio, cache)
    assert first.timing_source == "proportional" and plain.tts_calls == 1

    # Later run with an aligner: reuses the cached audio, measures timings once, persists them.
    aligned = _FakeTTS()
    aligned.word_aligner = _CountingAligner()
    second = synthesize_beat_cached(aligned, text, tmp_path / "b2.mp3", audio, cache)
    assert aligned.tts_calls == 0
    assert second.timing_source == "aligned" and second.words[1].start_ms == 100
    meta = json.loads(next(cache.glob("*.words.json")).read_text(encoding="utf-8"))
    assert meta["timing_source"] == "aligned"

    third = synthesize_beat_cached(aligned, text, tmp_path / "b3.mp3", audio, cache)
    assert aligned.word_aligner.calls == 1 and third.timing_source == "aligned"


def test_word_aligner_setting(monkeypatch) -> None:
    import dataclasses

    import engine.audio.word_aligner as wa
    from engine.audio.base import AudioProviderConfigError, get_word_aligner
    from engine.config import EngineSettings

    base = EngineSettings.load()
    assert get_word_aligner(dataclasses.replace(base, word_aligner="off")) is None

    monkeypatch.setattr(wa, "faster_whisper_available", lambda: False)
    assert get_word_aligner(dataclasses.replace(base, word_aligner="auto")) is None
    with pytest.raises(AudioProviderConfigError, match="faster-whisper"):
        get_word_aligner(dataclasses.replace(base, word_aligner="whisper"))
    with pytest.raises(AudioProviderConfigError, match="Unknown WORD_ALIGNER"):
        get_word_aligner(dataclasses.replace(base, word_aligner="maybe"))

    monkeypatch.setattr(wa, "faster_whisper_available", lambda: True)
    aligner = get_word_aligner(dataclasses.replace(base, word_aligner="auto", whisper_model="tiny.en"))
    assert isinstance(aligner, wa.WhisperWordAligner) and aligner.model_size == "tiny.en"


def test_find_unscripted_tail_cuts_inside_pause_before_extra_speech() -> None:
    from engine.audio.word_aligner import find_unscripted_tail

    # 10 ms windows: script speech to 1000 ms, decay, 800 ms pause, then extra speech.
    db = [-20.0] * 100 + [-40.0] * 10 + [-75.0] * 80 + [-20.0] * 30
    cut = find_unscripted_tail(db, last_word_end_ms=1000)
    assert cut is not None and 1100 <= cut <= 1300

    # Natural ending: decay into silence, nothing after -> no cut.
    assert find_unscripted_tail([-20.0] * 100 + [-75.0] * 60, 1000) is None
    # Short gap (< 200 ms) then more speech: could be the script itself -> never cut.
    assert find_unscripted_tail([-20.0] * 100 + [-75.0] * 15 + [-20.0] * 40, 1000) is None
    # A breath/blip after the pause that isn't sustained speech -> no cut.
    assert find_unscripted_tail([-20.0] * 100 + [-75.0] * 40 + [-30.0] * 4 + [-75.0] * 20, 1000) is None


@pytest.mark.skipif(shutil.which("ffmpeg") is None, reason="ffmpeg required")
def test_timed_words_trims_unscripted_tail(tmp_path: Path) -> None:
    import subprocess

    from engine.audio.base import probe_duration_ms

    clip = tmp_path / "beat.mp3"
    # 1 s tone (script), 0.8 s silence, 0.5 s tone (unscripted extra speech).
    subprocess.run(
        ["ffmpeg", "-y", "-loglevel", "error",
         "-f", "lavfi", "-i", "sine=f=220:d=1:sample_rate=24000",
         "-f", "lavfi", "-i", "anullsrc=r=24000:cl=mono:d=0.8",
         "-f", "lavfi", "-i", "sine=f=220:d=0.5:sample_rate=24000",
         "-filter_complex", "[0][1][2]concat=n=3:v=0:a=1", str(clip)],
        check=True,
    )

    class _Aligner:
        def align(self, text, audio_path, duration_ms):
            return [WordTiming(word="Done.", start_ms=0, end_ms=1000)]

    tts = _FakeTTS()
    tts.word_aligner = _Aligner()
    words, source, dur = tts.timed_words("Done.", clip, probe_duration_ms(clip))
    assert source == "aligned"
    assert 1050 <= dur <= 1350 and abs(probe_duration_ms(clip) - dur) < 5
    assert words[-1].end_ms <= dur
