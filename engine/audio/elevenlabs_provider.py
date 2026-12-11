"""Production ElevenLabs TTS provider using /with-timestamps for word alignment."""

from __future__ import annotations

import base64
from pathlib import Path

import httpx

from engine.audio.base import (
    AudioProvider,
    SynthesizedBeat,
    probe_duration_ms,
    proportional_word_timings,
)
from engine.models import ChannelAudio, WordTiming


class ElevenLabsProvider(AudioProvider):
    """Generates studio narration with character-to-word timestamp alignment."""

    name = "elevenlabs"

    def __init__(self, api_key: str, model_id: str = "eleven_multilingual_v2") -> None:
        self.api_key = api_key
        self.model_id = model_id

    @staticmethod
    def _alignment_to_words(alignment: dict) -> list[WordTiming]:
        chars = alignment.get("characters", [])
        starts = alignment.get("character_start_times_seconds", [])
        ends = alignment.get("character_end_times_seconds", [])
        words: list[WordTiming] = []
        buf: list[str] = []
        w_start: float | None = None
        w_end: float = 0.0

        for ch, s, e in zip(chars, starts, ends):
            if ch.isspace():
                if buf and w_start is not None:
                    words.append(
                        WordTiming(
                            word="".join(buf),
                            start_ms=int(round(w_start * 1000)),
                            end_ms=int(round(w_end * 1000)),
                        )
                    )
                    buf = []
                    w_start = None
            else:
                if w_start is None:
                    w_start = float(s)
                w_end = float(e)
                buf.append(ch)
        if buf and w_start is not None:
            words.append(
                WordTiming(
                    word="".join(buf),
                    start_ms=int(round(w_start * 1000)),
                    end_ms=int(round(w_end * 1000)),
                )
            )
        return words

    def synthesize_beat(
        self,
        text: str,
        output_path: Path,
        channel_audio: ChannelAudio,
    ) -> SynthesizedBeat:
        url = f"https://api.elevenlabs.io/v1/text-to-speech/{channel_audio.elevenlabs_voice_id}/with-timestamps"
        headers = {"xi-api-key": self.api_key, "Content-Type": "application/json"}
        payload = {
            "text": text,
            "model_id": channel_audio.elevenlabs_model or self.model_id,
            "voice_settings": {
                "stability": channel_audio.elevenlabs_stability,
                "similarity_boost": channel_audio.elevenlabs_similarity,
                "style": channel_audio.elevenlabs_style,
            },
        }
        with httpx.Client(timeout=45.0) as client:
            resp = client.post(url, headers=headers, json=payload)
            resp.raise_for_status()
            data = resp.json()

        audio_bytes = base64.b64decode(data["audio_base64"])
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_bytes(audio_bytes)

        duration_ms = probe_duration_ms(output_path)
        words = self._alignment_to_words(data.get("alignment") or {})
        if not words:
            words = proportional_word_timings(text, duration_ms)
        return SynthesizedBeat(
            audio_path=output_path,
            duration_ms=duration_ms,
            words=words,
        )
