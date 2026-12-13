"""Bring-your-own-voice audio provider (slices or copies local WAV/MP3 narration)."""

from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

from engine.audio.base import (
    AudioProvider,
    SynthesizedBeat,
    probe_duration_ms,
)
from engine.models import ChannelAudio


class LocalFileAudioProvider(AudioProvider):
    """Supports human-recorded narration files (or per-beat clips in a directory)."""

    name = "local_file"
    voices_text = False  # plays recorded clips per beat; passage voicing does not apply

    def __init__(self, source_path: Path) -> None:
        self.source_path = Path(source_path)
        self._beat_index = 0

    def _choose_clip(self) -> Path:
        """The source clip for the current beat (subclasses map beats to clips differently)."""
        if self.source_path.is_dir():
            clips = sorted(
                p for p in self.source_path.iterdir() if p.suffix.lower() in {".mp3", ".wav", ".m4a"}
            )
            return clips[min(self._beat_index - 1, len(clips) - 1)]
        return self.source_path

    def synthesize_beat(
        self,
        text: str,
        output_path: Path,
        channel_audio: ChannelAudio,
    ) -> SynthesizedBeat:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        self._beat_index += 1
        chosen = self._choose_clip()

        if chosen.suffix.lower() == ".mp3":
            shutil.copy2(chosen, output_path)
        else:
            subprocess.run(
                ["ffmpeg", "-y", "-i", str(chosen), "-q:a", "2", str(output_path)],
                capture_output=True,
                check=True,
            )

        duration_ms = probe_duration_ms(output_path)
        words, source, duration_ms = self.timed_words(text, output_path, duration_ms)
        return SynthesizedBeat(
            audio_path=output_path,
            duration_ms=duration_ms,
            words=words,
            timing_source=source,
        )
