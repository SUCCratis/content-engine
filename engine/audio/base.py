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


def get_audio_provider(settings: EngineSettings) -> AudioProvider:
    """Instantiate the configured AudioProvider with safe Edge-TTS default."""
    from engine.audio.edge_tts_provider import EdgeTTSProvider
    from engine.audio.elevenlabs_provider import ElevenLabsProvider
    from engine.audio.local_file_provider import LocalFileAudioProvider

    kind = settings.audio_provider.lower()
    if kind == "elevenlabs" and settings.elevenlabs_api_key:
        return ElevenLabsProvider(api_key=settings.elevenlabs_api_key)
    if kind == "local_file" and settings.local_audio_path:
        return LocalFileAudioProvider(source_path=Path(settings.local_audio_path))
    return EdgeTTSProvider()
