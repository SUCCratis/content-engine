"""Offline tests for the Gemini TTS provider (no network: the genai client is stubbed)."""

from __future__ import annotations

import math
import shutil
import struct
from pathlib import Path
from types import SimpleNamespace

import pytest

from engine.audio.gemini_tts_provider import GeminiTTSProvider, _pcm_rate, build_tts_prompt
from engine.audio.timeline import _beat_cache_key
from engine.models import ChannelAudio


def _tone_pcm(seconds: float, rate: int = 24000) -> bytes:
    n = int(seconds * rate)
    return b"".join(
        struct.pack("<h", int(8000 * math.sin(2 * math.pi * 220 * i / rate))) for i in range(n)
    )


class _FakeModels:
    def __init__(self, pcm: bytes) -> None:
        self.pcm = pcm
        self.calls: list[dict] = []

    def generate_content(self, model, contents, config):
        self.calls.append({"model": model, "contents": contents, "config": config})
        blob = SimpleNamespace(data=self.pcm, mime_type="audio/L16;codec=pcm;rate=24000")
        part = SimpleNamespace(inline_data=blob)
        return SimpleNamespace(candidates=[SimpleNamespace(content=SimpleNamespace(parts=[part]))])


def test_prompt_and_rate_helpers() -> None:
    assert _pcm_rate("audio/L16;codec=pcm;rate=24000") == 24000
    assert _pcm_rate(None) == 24000
    assert build_tts_prompt("  Hello.  ", "") == "Hello."
    assert build_tts_prompt("Hello.", "Read calmly") == "Read calmly:\nHello."


def test_cache_key_tracks_gemini_voice_and_style() -> None:
    a = ChannelAudio()
    b = ChannelAudio(gemini_voice="Kore")
    c = ChannelAudio(gemini_style="Excited")
    keys = {_beat_cache_key("gemini_tts", x, "Same line.") for x in (a, b, c)}
    assert len(keys) == 3


@pytest.mark.skipif(shutil.which("ffmpeg") is None, reason="ffmpeg required")
def test_synthesize_beat_writes_mp3_with_word_timings(tmp_path: Path) -> None:
    provider = GeminiTTSProvider.__new__(GeminiTTSProvider)
    provider.model = "gemini-3.8-flash-tts"
    provider.max_retries = 0
    fake = _FakeModels(_tone_pcm(1.5))
    provider._client = SimpleNamespace(models=fake)

    text = "Insurance premiums rose sharply this year."
    out = tmp_path / "b01.mp3"
    synth = provider.synthesize_beat(text, out, ChannelAudio(gemini_voice="Charon"))

    assert out.exists() and out.stat().st_size > 0
    assert 1200 <= synth.duration_ms <= 1800
    assert [w.word for w in synth.words] == text.split()
    assert synth.words[-1].end_ms <= synth.duration_ms
    assert fake.calls[0]["contents"].endswith(text)
    voice = fake.calls[0]["config"].speech_config.voice_config.prebuilt_voice_config.voice_name
    assert voice == "Charon"


def test_custom_voice_id_routes_to_voice_field() -> None:
    from engine.audio.gemini_tts_provider import build_voice_config

    custom = build_voice_config("voice_adqydjfvlosh")
    assert custom.voice == "voice_adqydjfvlosh" and custom.prebuilt_voice_config is None
    prebuilt = build_voice_config("Charon")
    assert prebuilt.voice is None and prebuilt.prebuilt_voice_config.voice_name == "Charon"


def test_strip_tail_artifact_removes_loud_end_burst() -> None:
    import numpy as np

    from engine.audio.gemini_tts_provider import strip_tail_artifact

    rate = 24000
    rng = np.random.default_rng(0)
    t = np.arange(int(rate * 1.0)) / rate
    # Speech that decays to a faint tail (like real Gemini output before the glitch).
    speech = (6000 * np.sin(2 * np.pi * 180 * t) * np.linspace(1, 0.005, t.size)).astype(np.int16)
    burst1 = rng.integers(-16000, 16000, int(rate * 0.05)).astype(np.int16)
    dip = rng.integers(-60, 60, int(rate * 0.03)).astype(np.int16)
    burst2 = rng.integers(-16000, 16000, int(rate * 0.09)).astype(np.int16)
    noisy = np.concatenate([speech, burst1, dip, burst2])
    out = np.frombuffer(strip_tail_artifact(noisy.tobytes(), rate), np.int16)
    assert speech.size - 480 <= out.size <= speech.size + 240
    assert np.abs(out[-240:]).max() < 1000

    # Loud speech that ends naturally (no quiet-to-loud jump) keeps its full length.
    loud = (12000 * np.sin(2 * np.pi * 180 * t)).astype(np.int16)
    assert np.frombuffer(strip_tail_artifact(loud.tobytes(), rate), np.int16).size == loud.size


def test_strip_head_artifact_removes_leading_click() -> None:
    import numpy as np

    from engine.audio.gemini_tts_provider import strip_head_artifact

    rate = 24000
    click = np.full(120, 25000, np.int16)  # ~5 ms near-full-scale spike
    silence = np.zeros(int(rate * 0.15), np.int16)
    t = np.arange(int(rate * 0.5)) / rate
    speech = (8000 * np.sin(2 * np.pi * 180 * t)).astype(np.int16)
    out = np.frombuffer(
        strip_head_artifact(np.concatenate([click, silence, speech]).tobytes(), rate), np.int16
    )
    assert speech.size <= out.size <= speech.size + rate * 30 // 1000
    assert np.abs(out[:120]).max() < 2000  # starts faded/quiet, no spike


def test_strip_head_artifact_click_right_before_speech() -> None:
    import numpy as np

    from engine.audio.gemini_tts_provider import strip_head_artifact

    rate = 24000
    click = np.full(120, 25000, np.int16)
    gap = np.zeros(240, np.int16)  # only 10 ms between click and voice
    t = np.arange(int(rate * 0.5)) / rate
    speech = (8000 * np.sin(2 * np.pi * 180 * t)).astype(np.int16)
    out = np.frombuffer(
        strip_head_artifact(np.concatenate([click, gap, speech]).tobytes(), rate), np.int16
    )
    assert np.abs(out[:240]).max() < 9000  # no full-scale click survives
    assert out.size >= speech.size


def _settings(**overrides):
    import dataclasses

    from engine.config import EngineSettings

    base = EngineSettings.load()
    return dataclasses.replace(
        base,
        **{
            "gemini_api_key": "",
            "gemini_tts_api_key": "",
            "elevenlabs_api_key": "",
            "local_audio_path": "",
            **overrides,
        },
    )


@pytest.mark.parametrize(
    ("tts_key", "main_key", "expected"),
    [
        ("tts-key", "main-key", "tts-key"),  # dedicated TTS key wins
        ("", "main-key", "main-key"),  # empty TTS key falls back to GEMINI_API_KEY
    ],
)
def test_gemini_tts_key_selection(monkeypatch, tts_key: str, main_key: str, expected: str) -> None:
    import engine.audio.gemini_tts_provider as mod
    from engine.audio.base import get_audio_provider

    seen: dict = {}

    class _FakeProvider:
        name = "gemini_tts"

        def __init__(self, api_key: str, model: str) -> None:
            seen["api_key"] = api_key

    monkeypatch.setattr(mod, "GeminiTTSProvider", _FakeProvider)
    get_audio_provider(
        _settings(audio_provider="gemini_tts", gemini_tts_api_key=tts_key, gemini_api_key=main_key)
    )
    assert seen["api_key"] == expected


@pytest.mark.parametrize(
    ("kind", "env_name"),
    [
        ("gemini_tts", "GEMINI_API_KEY"),
        ("elevenlabs", "ELEVENLABS_API_KEY"),
        ("local_file", "LOCAL_AUDIO_PATH"),
    ],
)
def test_chosen_provider_without_key_fails_loudly(kind: str, env_name: str) -> None:
    from engine.audio.base import AudioProviderConfigError, get_audio_provider

    with pytest.raises(AudioProviderConfigError, match=env_name):
        get_audio_provider(_settings(audio_provider=kind))


def test_unknown_provider_fails_and_edge_default_still_works() -> None:
    from engine.audio.base import AudioProviderConfigError, get_audio_provider

    with pytest.raises(AudioProviderConfigError, match="Unknown AUDIO_PROVIDER"):
        get_audio_provider(_settings(audio_provider="gemini-tts"))
    assert get_audio_provider(_settings(audio_provider="edge_tts")).name == "edge_tts"
    assert get_audio_provider(_settings(audio_provider="")).name == "edge_tts"


def test_empty_response_is_retried_then_succeeds(monkeypatch) -> None:
    import engine.audio.gemini_tts_provider as mod

    monkeypatch.setattr(mod.time, "sleep", lambda s: None)
    good = _FakeModels(b"\x00\x01" * 10)
    responses = [
        SimpleNamespace(candidates=None),  # no candidates at all
        SimpleNamespace(candidates=[SimpleNamespace(content=None, finish_reason="OTHER")]),
    ]

    class _Flaky:
        def generate_content(self, model, contents, config):
            return responses.pop(0) if responses else good.generate_content(model, contents, config)

    provider = GeminiTTSProvider.__new__(GeminiTTSProvider)
    provider.model, provider.max_retries = "m", 4
    provider._client = SimpleNamespace(models=_Flaky())
    pcm, rate = provider._generate_pcm("Hello.", "Charon")
    assert pcm == b"\x00\x01" * 10 and rate == 24000


def test_empty_response_gives_up_with_clear_error(monkeypatch) -> None:
    import engine.audio.gemini_tts_provider as mod

    monkeypatch.setattr(mod.time, "sleep", lambda s: None)

    class _AlwaysEmpty:
        calls = 0

        def generate_content(self, model, contents, config):
            _AlwaysEmpty.calls += 1
            return SimpleNamespace(candidates=[])

    provider = GeminiTTSProvider.__new__(GeminiTTSProvider)
    provider.model, provider.max_retries = "m", 2
    provider._client = SimpleNamespace(models=_AlwaysEmpty())
    with pytest.raises(mod.EmptyTTSResponse, match="no audio data"):
        provider._generate_pcm("Hello.", "Charon")
    assert _AlwaysEmpty.calls == 3
