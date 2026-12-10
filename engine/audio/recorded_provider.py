"""AUDIO_PROVIDER=recorded: per-beat takes from the recording studio, optionally voice-converted.

Takes live at `episodes/<slug>/audio/recorded/<beat_id>.wav` (written by
`python -m engine record`). Each take goes through the S2S converter (cached by the
take's SHA-256), then down the ordinary `local_file` path, so Whisper alignment and
the unscripted-tail trim work unchanged.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from engine.audio.base import AudioProviderConfigError, SynthesizedBeat
from engine.audio.local_file_provider import LocalFileAudioProvider
from engine.audio.s2s import (
    SpeechToSpeechConverter,
    convert_cached,
    file_sha256,
    get_s2s_converter,
)
from engine.config import EngineSettings
from engine.models import ChannelAudio


def recorded_dir(work_dir: Path) -> Path:
    """`episodes/<slug>/audio/recorded` for an audio work dir `episodes/<slug>/audio`."""
    return Path(work_dir) / "recorded"


class RecordedTakesProvider(LocalFileAudioProvider):
    """Uses the kept take for each beat, converted to the target voice."""

    name = "recorded"

    def __init__(
        self,
        settings: EngineSettings,
        converter: SpeechToSpeechConverter | None = None,
    ) -> None:
        super().__init__(source_path=Path("."))
        self.settings = settings
        self.converter = converter
        self._work_dir: Path | None = None
        self._take: Path | None = None
        self._take_sha = ""

    def prepare(self, storyboard: Any, work_dir: Path) -> None:
        self._work_dir = Path(work_dir)
        missing = [
            b.id for b in storyboard.beats if not (recorded_dir(work_dir) / f"{b.id}.wav").exists()
        ]
        if missing:
            shown = ", ".join(missing[:8]) + (" ..." if len(missing) > 8 else "")
            raise AudioProviderConfigError(
                f"AUDIO_PROVIDER=recorded but {len(missing)}/{len(storyboard.beats)} beats have no kept "
                f"take ({shown}). Record them with: uv run python -m engine record "
                f"{Path(work_dir).parent.as_posix()}"
            )
        if self.converter is None:
            self.converter = get_s2s_converter(
                self.settings, channel_voice_id=storyboard.channel_profile.audio.elevenlabs_voice_id
            )

    def bind_beat(self, beat_id: str, work_dir: Path) -> None:
        self._work_dir = Path(work_dir)
        self._take = recorded_dir(work_dir) / f"{beat_id}.wav"
        if not self._take.exists():
            raise AudioProviderConfigError(f"No kept take for beat {beat_id}: {self._take}")
        self._take_sha = file_sha256(self._take)

    def cache_token(self) -> str:
        conv = self.converter.cache_id() if self.converter is not None else "unset"
        return f"take={self._take_sha}|s2s={conv}"

    def _choose_clip(self) -> Path:
        assert self._take is not None and self._work_dir is not None and self.converter is not None
        return convert_cached(self.converter, self._take, self._work_dir / "converted")

    def synthesize_beat(
        self, text: str, output_path: Path, channel_audio: ChannelAudio
    ) -> SynthesizedBeat:
        if self._take is None:
            raise AudioProviderConfigError("RecordedTakesProvider.bind_beat() was not called.")
        return super().synthesize_beat(text, output_path, channel_audio)
