"""Base AudioProvider contract and factory."""

from __future__ import annotations

import subprocess
from abc import ABC, abstractmethod
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from engine.config import EngineSettings
from engine.models import ChannelAudio, WordTiming


@dataclass
class SynthesizedBeat:
    """Audio file, exact duration, and word timings for one Beat."""

    audio_path: Path
    duration_ms: int
    words: list[WordTiming]
    # "native" (TTS returned timestamps), "aligned" (measured by the word aligner),
    # or "proportional" (estimated; the beat cache re-aligns these once an aligner exists).
    timing_source: str = "native"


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
    # True for providers that speak any text (TTS); False for ones that play per-beat recordings.
    voices_text: bool = True
    # Set by get_audio_provider for providers whose TTS returns no word timestamps.
    word_aligner: Any = None

    def timed_words(
        self, text: str, audio_path: Path, duration_ms: int
    ) -> tuple[list[WordTiming], str, int]:
        """Word timings and the clip's (possibly shortened) duration.

        With an aligner, timings are measured, and any unscripted speech the voice
        added after the last script word is cut from `audio_path` in place.
        Without one, timings are proportional estimates and the audio is untouched.
        """
        if self.word_aligner is not None:
            words = self.word_aligner.align(text, audio_path, duration_ms)
            if words is not None:
                from engine.audio.word_aligner import _db_track, find_unscripted_tail, trim_audio

                cut_ms = find_unscripted_tail(_db_track(audio_path), words[-1].end_ms)
                if cut_ms is not None and cut_ms < duration_ms:
                    print(
                        f"    Trimmed {(duration_ms - cut_ms) / 1000:.1f}s of unscripted speech "
                        f"after the script in {audio_path.name}"
                    )
                    trim_audio(audio_path, cut_ms)
                    duration_ms = probe_duration_ms(audio_path)
                    words = [
                        w.model_copy(update={"end_ms": min(w.end_ms, duration_ms)}) for w in words
                    ]
                return words, "aligned", duration_ms
        return proportional_word_timings(text, duration_ms), "proportional", duration_ms

    def prepare(self, storyboard: Any, work_dir: Path) -> None:
        """Called once before an episode's beats are voiced. Default: nothing to do."""

    def bind_beat(self, beat_id: str, work_dir: Path) -> None:
        """Called before each beat is voiced (cached or not). Default: nothing to do."""

    def cache_token(self) -> str:
        """Extra beat-cache key input for the bound beat (e.g. the recorded take's hash). Default: none."""
        return ""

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


_warned_no_aligner = False


def get_word_aligner(settings: EngineSettings):
    """WORD_ALIGNER: auto (Whisper if installed) | whisper (required) | off (proportional timing)."""
    global _warned_no_aligner
    from engine.audio.word_aligner import WhisperWordAligner, faster_whisper_available

    mode = (settings.word_aligner or "auto").strip().lower()
    if mode == "off":
        return None
    if mode not in {"auto", "whisper"}:
        raise AudioProviderConfigError(f"Unknown WORD_ALIGNER={mode!r}. Use auto | whisper | off.")
    if not faster_whisper_available():
        if mode == "whisper":
            raise AudioProviderConfigError(
                "WORD_ALIGNER=whisper but faster-whisper is not installed. "
                "Run: uv sync --extra dev --extra align"
            )
        if not _warned_no_aligner:
            _warned_no_aligner = True
            print(
                "WARNING: faster-whisper not installed; word timings for this voice are estimated, "
                "so cues may drift. Install with: uv sync --extra dev --extra align"
            )
        return None
    return WhisperWordAligner(model_size=settings.whisper_model, device=settings.whisper_device)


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

        provider: AudioProvider = GeminiTTSProvider(
            api_key=_require(
                settings.gemini_tts_api_key or settings.gemini_api_key,
                "GEMINI_TTS_API_KEY (or GEMINI_API_KEY)",
            ),
            model=settings.gemini_tts_model,
        )
        provider.word_aligner = get_word_aligner(settings)
        return provider
    if kind == "recorded":
        from engine.audio.recorded_provider import RecordedTakesProvider
        from engine.audio.s2s import S2SConfigError, check_s2s_settings

        try:
            check_s2s_settings(settings)  # missing S2S_PROVIDER or key fails before any work starts
        except S2SConfigError as exc:
            raise AudioProviderConfigError(str(exc)) from exc
        provider = RecordedTakesProvider(settings=settings)
        provider.word_aligner = get_word_aligner(settings)
        return provider
    if kind == "local_file":
        provider = LocalFileAudioProvider(
            source_path=Path(_require(settings.local_audio_path, "LOCAL_AUDIO_PATH"))
        )
        provider.word_aligner = get_word_aligner(settings)
        return provider
    raise AudioProviderConfigError(
        f"Unknown AUDIO_PROVIDER={kind!r}. Use edge_tts | elevenlabs | gemini_tts | local_file | recorded."
    )
