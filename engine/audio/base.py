"""Base AudioProvider contract and factory."""

from __future__ import annotations

import subprocess
from abc import ABC, abstractmethod
from dataclasses import dataclass
from pathlib import Path

from engine.config import EngineSettings
from engine.models import ChannelAudio, WordTiming


@dataclass
class SynthesizedBeat:
    """Audio file, exact duration, and word timings for one Beat."""

    audio_path: Path
    duration_ms: int
    words: list[WordTiming]


def probe_duration_ms(media_path: Path) -> int:
    """Read exact audio duration in milliseconds via ffprobe."""
    cmd = [
        "ffprobe",
        "-v",
        "error",
        "-show_entries",
        "format=duration",
        "-of",
        "default=noprint_wrappers=1:nokey=1",
        str(media_path),
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, check=True)
    seconds = float(res.stdout.strip())
    return max(100, int(round(seconds * 1000)))


def proportional_word_timings(text: str, duration_ms: int) -> list[WordTiming]:
    """Fallback word timing estimator proportional to character length."""
    raw_words = [w for w in text.split() if w]
    if not raw_words:
        return []
    weights = [max(2, len(w)) for w in raw_words]
    total_w = sum(weights)
    cursor = 0
    timings: list[WordTiming] = []
    usable_ms = max(200, duration_ms - 80)
    for w, wt in zip(raw_words, weights):
        span = max(80, int(round(usable_ms * (wt / total_w))))
        end = min(duration_ms, cursor + span)
        timings.append(WordTiming(word=w, start_ms=cursor, end_ms=end))
        cursor = end
    return timings


class AudioProvider(ABC):
    """Abstract voice synthesis / alignment provider."""

    name: str = "base"

    @abstractmethod
    def synthesize_beat(
        self,
        text: str,
        output_path: Path,
        channel_audio: ChannelAudio,
    ) -> SynthesizedBeat:
        """Synthesize or extract one beat's narration audio + word timings."""


class AudioProviderConfigError(RuntimeError):
    """AUDIO_PROVIDER names a provider whose required setting is missing or unknown."""


def get_audio_provider(settings: EngineSettings) -> AudioProvider:
    """Instantiate the configured AudioProvider (Edge-TTS when AUDIO_PROVIDER is unset/edge_tts).

    A chosen provider never silently falls back to Edge-TTS: a missing key or path
    raises, so a narration run can't quietly come out in the wrong voice.
    """
    from engine.audio.edge_tts_provider import EdgeTTSProvider
    from engine.audio.elevenlabs_provider import ElevenLabsProvider
    from engine.audio.local_file_provider import LocalFileAudioProvider

    kind = (settings.audio_provider or "edge_tts").strip().lower()

    def _require(value: str, env_name: str) -> str:
        if not value:
            raise AudioProviderConfigError(
                f"AUDIO_PROVIDER={kind} but {env_name} is empty. Set {env_name} in .env, "
                f"or set AUDIO_PROVIDER=edge_tts to use the free Edge voice."
            )
        return value

    if kind == "edge_tts":
        return EdgeTTSProvider()
    if kind == "elevenlabs":
        return ElevenLabsProvider(api_key=_require(settings.elevenlabs_api_key, "ELEVENLABS_API_KEY"))
    if kind == "gemini_tts":
        from engine.audio.gemini_tts_provider import GeminiTTSProvider

        return GeminiTTSProvider(
            api_key=_require(
                settings.gemini_tts_api_key or settings.gemini_api_key,
                "GEMINI_TTS_API_KEY (or GEMINI_API_KEY)",
            ),
            model=settings.gemini_tts_model,
        )
    if kind == "local_file":
        return LocalFileAudioProvider(
            source_path=Path(_require(settings.local_audio_path, "LOCAL_AUDIO_PATH"))
        )
    raise AudioProviderConfigError(
        f"Unknown AUDIO_PROVIDER={kind!r}. Use edge_tts | elevenlabs | gemini_tts | local_file."
    )
