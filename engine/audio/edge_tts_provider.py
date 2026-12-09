"""Free neural TTS provider using edge-tts with native WordBoundary millisecond timestamps."""

from __future__ import annotations

import asyncio
from pathlib import Path

import edge_tts

from engine.audio.base import (
    AudioProvider,
    SynthesizedBeat,
    probe_duration_ms,
    proportional_word_timings,
)
from engine.models import ChannelAudio, WordTiming


class EdgeTTSProvider(AudioProvider):
    """Uses Microsoft Edge neural voices with native WordBoundary events."""

    name = "edge_tts"

    async def _synth_async(
        self,
        text: str,
        output_path: Path,
        voice: str,
        rate: str,
    ) -> list[WordTiming]:
        communicate = edge_tts.Communicate(
            text=text,
            voice=voice,
            rate=rate,
            boundary="WordBoundary",
        )
        words: list[WordTiming] = []
        audio_chunks: list[bytes] = []

        async for chunk in communicate.stream():
            ctype = chunk.get("type")
            if ctype == "audio":
                audio_chunks.append(chunk["data"])
            elif ctype == "WordBoundary":
                start_ms = int(round(chunk["offset"] / 10_000))
                dur_ms = int(round(chunk["duration"] / 10_000))
                words.append(
                    WordTiming(
                        word=str(chunk["text"]),
                        start_ms=start_ms,
                        end_ms=max(start_ms + 40, start_ms + dur_ms),
                    )
                )

        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_bytes(b"".join(audio_chunks))
        return words

    def synthesize_beat(
        self,
        text: str,
        output_path: Path,
        channel_audio: ChannelAudio,
    ) -> SynthesizedBeat:
        import time

        last_err: Exception | None = None
        words: list[WordTiming] = []
        for attempt in range(4):
            try:
                words = asyncio.run(
                    self._synth_async(
                        text=text,
                        output_path=output_path,
                        voice=channel_audio.edge_voice,
                        rate=channel_audio.rate,
                    )
                )
                last_err = None
                break
            except Exception as exc:
                last_err = exc
                if attempt < 3:
                    time.sleep(1.5 * (attempt + 1))
        if last_err is not None:
            raise last_err
        duration_ms = probe_duration_ms(output_path)
        if not words:
            words = proportional_word_timings(text, duration_ms)
        return SynthesizedBeat(
            audio_path=output_path,
            duration_ms=duration_ms,
            words=words,
        )
