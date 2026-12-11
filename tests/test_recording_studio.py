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


# ---- speech-to-speech provider wiring ---------------------------------------
import dataclasses
import json

import httpx

from engine.audio.base import AudioProviderConfigError, get_audio_provider
from engine.audio.recorded_provider import RecordedTakesProvider
from engine.audio.s2s import ElevenLabsVoiceChanger, S2SConfigError
from engine.config import EngineSettings


def _settings(tmp_path: Path, **kw) -> EngineSettings:
    base = EngineSettings.load(tmp_path)
    return dataclasses.replace(base, **kw)


def test_recorded_provider_requires_explicit_s2s_and_key(tmp_path: Path) -> None:
    with pytest.raises(AudioProviderConfigError, match="S2S_PROVIDER"):
        get_audio_provider(_settings(tmp_path, audio_provider="recorded", s2s_provider="", word_aligner="off"))
    with pytest.raises(AudioProviderConfigError, match="ELEVENLABS_API_KEY"):
        get_audio_provider(
            _settings(tmp_path, audio_provider="recorded", s2s_provider="elevenlabs",
                      elevenlabs_api_key="", word_aligner="off")
        )
    with pytest.raises(AudioProviderConfigError, match="not implemented"):
        get_audio_provider(_settings(tmp_path, audio_provider="recorded", s2s_provider="local", word_aligner="off"))
    p = get_audio_provider(_settings(tmp_path, audio_provider="recorded", s2s_provider="none", word_aligner="off"))
    assert isinstance(p, RecordedTakesProvider)


def test_elevenlabs_voice_changer_request_shape(tmp_path: Path) -> None:
    seen = {}

    def handler(req: httpx.Request) -> httpx.Response:
        seen["url"] = str(req.url)
        seen["key"] = req.headers.get("xi-api-key")
        seen["body"] = req.content
        return httpx.Response(200, content=b"ID3fake-mp3")

    take = tmp_path / "b01.wav"
    write_wav_mono(take, _tone(0.2), SR)
    conv = ElevenLabsVoiceChanger(
        api_key="test-key", voice_id="VOICE123", http_client=httpx.Client(transport=httpx.MockTransport(handler))
    )
    out = tmp_path / "out.mp3"
    conv.convert(take, out)
    assert out.read_bytes() == b"ID3fake-mp3"
    assert seen["url"].startswith("https://api.elevenlabs.io/v1/voice-changer/VOICE123")
    assert "output_format=mp3_44100_128" in seen["url"]
    assert seen["key"] == "test-key"
    assert b'name="audio"' in seen["body"] and b"eleven_multilingual_sts_v2" in seen["body"]
    with pytest.raises(S2SConfigError):
        ElevenLabsVoiceChanger(api_key="", voice_id="x")


def test_recorded_provider_cache_token_tracks_take(tmp_path: Path) -> None:
    from types import SimpleNamespace

    work = tmp_path / "ep" / "audio"
    (work / "recorded").mkdir(parents=True)
    sb = SimpleNamespace(
        beats=[SimpleNamespace(id="b01"), SimpleNamespace(id="b02")],
        channel_profile=SimpleNamespace(audio=SimpleNamespace(elevenlabs_voice_id="v")),
    )
    prov = RecordedTakesProvider(_settings(tmp_path, s2s_provider="none"))
    write_wav_mono(work / "recorded" / "b01.wav", _tone(0.2), SR)
    with pytest.raises(AudioProviderConfigError, match="b02"):
        prov.prepare(sb, work)
    write_wav_mono(work / "recorded" / "b02.wav", _tone(0.2), SR)
    prov.prepare(sb, work)
    prov.bind_beat("b01", work)
    t1 = prov.cache_token()
    write_wav_mono(work / "recorded" / "b01.wav", _tone(0.3), SR)  # re-recorded
    prov.bind_beat("b01", work)
    assert prov.cache_token() != t1


# ---- paragraph mode, coach, server -------------------------------------------
from engine.studio.paragraph import split_paragraph_take


def test_paragraph_split_cuts_between_beats(tmp_path: Path) -> None:
    gap = np.zeros(int(0.6 * SR), np.float32)
    x = np.concatenate([_tone(1.0), gap, _tone(1.0, hz=180)])
    wav = tmp_path / "para.wav"
    write_wav_mono(wav, x, SR)
    asr = [AsrWord("one", 0, 450), AsrWord("two", 500, 1000), AsrWord("three", 1600, 2100), AsrWord("four", 2150, 2600)]
    parts = split_paragraph_take(wav, ["b01", "b02"], ["One two.", "Three four."], asr, tmp_path / "out")
    d1 = analyze_take(parts[0], "One two.").duration_ms
    d2 = analyze_take(parts[1], "Three four.").duration_ms
    # Cut in the middle of the 1.0-1.6 s gap (~1.3 s), plus 120 ms padding on each side.
    assert 1300 <= d1 <= 1550 and 1250 <= d2 <= 1500


def test_coach_returns_at_most_two_notes(tmp_path: Path) -> None:
    from types import SimpleNamespace

    from engine.studio.coach import coach_take

    calls = []

    class Models:
        def generate_content(self, model, contents, config):
            calls.append(model)
            return SimpleNamespace(text="- Slow down on the number\n- Lift the last word\n- third")

    wav = tmp_path / "t.wav"
    write_wav_mono(wav, _tone(0.2), SR)
    s = _settings(tmp_path, llm_coach_model="gemini-test-audio")
    notes = coach_take(s, wav, "Rates rose.", client=SimpleNamespace(models=Models()))
    assert notes == ["Slow down on the number", "Lift the last word"]
    assert calls == ["gemini-test-audio"]


def test_studio_take_keep_flow(tmp_path: Path) -> None:
    import shutil

    if not shutil.which("ffmpeg"):
        pytest.skip("ffmpeg not installed")
    from engine.studio.server import Studio

    ep = tmp_path / "ep"
    ep.mkdir()
    (ep / "04_storyboard.json").write_text(json.dumps({"beats": [
        {"id": "b01", "narration": "First line here.", "target_seconds": 2},
        {"id": "b02", "narration": "Second line.", "target_seconds": 2},
    ]}), encoding="utf-8")
    studio = Studio(_settings(tmp_path), ep, aligner=None)
    up = tmp_path / "up.wav"
    write_wav_mono(up, np.concatenate([np.zeros(SR // 5, np.float32), _tone(1.0)]), SR)
    res = studio.take("b01", up.read_bytes())
    assert 1 <= len(res["notes"]) <= 2
    st = studio.state()
    assert st["beats"][0]["pending"] and st["beats"][0]["status"] == "missing"
    studio.store.keep("b01", "First line here.")
    assert studio.state()["beats"][0]["status"] == "kept"
    with pytest.raises(KeyError):
        studio.take("../x", b"")


def test_script_reader_skips_metadata_lines() -> None:
    from engine.studio.script_source import parse_script_beats

    text = (
        "## Beat: b01 (duration=7s)\n"
        "Chapter: Opening\n"
        "Headline: Prices climb\n"
        "Data: stat:fact_1\n"
        "VisualDirection: big number\n"
        "[CUE 0.5s highlight]\n"
        "Prices rose fast this year.\n"
    )
    beats = parse_script_beats(text)
    assert len(beats) == 1
    assert beats[0].narration == "Prices rose fast this year."
    assert beats[0].chapter == "Opening"
    assert beats[0].target_seconds == 7.0
