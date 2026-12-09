"""Google AI Studio (Gemini) TTS provider: steerable prebuilt voices, PCM -> MP3 via ffmpeg.

Gemini TTS returns raw 16-bit mono PCM without word timestamps, so word timings are
estimated proportionally over the speech span (leading/trailing silence trimmed by ffmpeg).
"""

from __future__ import annotations

import re
import subprocess
import time
from pathlib import Path

from engine.audio.base import (
    AudioProvider,
    SynthesizedBeat,
    probe_duration_ms,
)
from engine.models import ChannelAudio

DEFAULT_GEMINI_TTS_MODEL = "gemini-3.8-flash-tts"
_RETRYABLE = ("429", "503", "RESOURCE_EXHAUSTED", "UNAVAILABLE", "overloaded")


def _pcm_rate(mime_type: str | None) -> int:
    match = re.search(r"rate=(\d+)", mime_type or "")
    return int(match.group(1)) if match else 24000


def build_tts_prompt(text: str, style: str) -> str:
    """Prefix the narration with a style direction; Gemini speaks only the quoted script."""
    style = (style or "").strip()
    if not style:
        return text.strip()
    return f"{style}:\n{text.strip()}"


def build_voice_config(voice: str):
    """Custom AI Studio voices (`voice_...` IDs) use `voice`; prebuilt names like `Charon` use prebuilt_voice_config."""
    from google.genai import types

    voice = voice.strip()
    if voice.startswith("voice_"):
        return types.VoiceConfig(voice=voice)
    return types.VoiceConfig(prebuilt_voice_config=types.PrebuiltVoiceConfig(voice_name=voice))


def strip_tail_artifact(
    pcm: bytes,
    rate: int,
    burst_db: float = -12.0,
    quiet_db: float = -30.0,
    search_ms: int = 450,
    fade_ms: int = 20,
) -> bytes:
    """Remove Gemini TTS's end-of-clip static burst and fade the tail out.

    Gemini appends a ~170 ms burst (two ~-6 dB noise bursts split by a short dip)
    after the speech has already decayed. Its signature is an abrupt jump from
    quiet (< quiet_db) to very loud (> burst_db) within 10-20 ms inside the final
    `search_ms`. Cut at the earliest such onset, then fade so the cut never clicks.
    """
    import numpy as np

    x = np.frombuffer(pcm, dtype=np.int16).astype(np.float32)
    win = max(1, rate // 100)  # 10 ms
    n_win = len(x) // win
    if n_win < 4:
        return pcm
    seg = x[: n_win * win].reshape(n_win, win) / 32768.0
    db = 20 * np.log10(np.sqrt(np.mean(seg**2, axis=1)) + 1e-9)

    end = len(x)
    for k in range(max(2, n_win - search_ms // 10), n_win):
        if db[k] > burst_db and min(db[k - 1], db[k - 2]) < quiet_db:
            end = (k - 1) * win if db[k - 1] > quiet_db else k * win
            break
    x = x[:end]
    fade = min(len(x), rate * fade_ms // 1000)
    if fade:
        x[-fade:] *= np.linspace(1.0, 0.0, fade, dtype=np.float32)
    return x.astype(np.int16).tobytes()


def strip_head_artifact(
    pcm: bytes,
    rate: int,
    speech_db: float = -40.0,
    sustain_ms: int = 30,
    lead_ms: int = 20,
    fade_ms: int = 10,
) -> bytes:
    """Drop Gemini's leading click and silence; start just before sustained speech.

    Gemini clips open with a ~5 ms near-full-scale spike. Speech is the first run of
    `sustain_ms` consecutive 10 ms windows above `speech_db`, which a click can't fake.
    Keep `lead_ms` before it (so soft consonants survive) and fade in over `fade_ms`.
    """
    import numpy as np

    x = np.frombuffer(pcm, dtype=np.int16).astype(np.float32)
    win = max(1, rate // 100)
    n_win = len(x) // win
    need = max(1, sustain_ms // 10)
    if n_win < need + 1:
        return pcm
    seg = x[: n_win * win].reshape(n_win, win) / 32768.0
    loud = 20 * np.log10(np.sqrt(np.mean(seg**2, axis=1)) + 1e-9) > speech_db

    start = 0
    for k in range(n_win - need + 1):
        if loud[k : k + need].all():
            start = max(0, k * win - rate * lead_ms // 1000)
            # Any loud window inside the lead-in is isolated (the click): start after it.
            for j in range(k - 1, start // win - 1, -1):
                if loud[j]:
                    start = (j + 1) * win
                    break
            break
    x = x[start:]

    # Fine pass (2.5 ms blocks, first 30 ms): a blip followed by a near-silent dip is
    # click residue (or a click touching the voice); start after the last such dip.
    blk = max(1, rate // 400)
    n_blk = min(len(x) // blk, 12)
    peaks = [float(np.abs(x[i * blk : (i + 1) * blk]).max()) / 32768.0 for i in range(n_blk)]
    seen_blip = False
    cut = 0
    for i, p in enumerate(peaks):
        if p > 0.03:
            seen_blip = True
        elif seen_blip and p < 0.01:
            cut = (i + 1) * blk
            seen_blip = False
    x = x[cut:]

    fade = min(len(x), rate * fade_ms // 1000)
    if fade:
        x[:fade] *= np.linspace(0.0, 1.0, fade, dtype=np.float32)
    return x.astype(np.int16).tobytes()


def pcm_to_mp3(pcm: bytes, rate: int, output_path: Path) -> None:
    """Encode raw s16le mono PCM to MP3, trimming trailing silence.

    Leading silence is handled by strip_head_artifact (ffmpeg's silenceremove would
    latch onto Gemini's opening click and keep it).
    """
    output_path.parent.mkdir(parents=True, exist_ok=True)
    trim = "areverse,silenceremove=start_periods=1:start_threshold=-50dB:start_silence=0.08,areverse"
    cmd = [
        "ffmpeg", "-y", "-loglevel", "error",
        "-f", "s16le", "-ar", str(rate), "-ac", "1", "-i", "pipe:0",
        "-af", trim,
        "-codec:a", "libmp3lame", "-b:a", "192k",
        str(output_path),
    ]
    subprocess.run(cmd, input=pcm, capture_output=True, check=True)


class EmptyTTSResponse(RuntimeError):
    """Gemini answered without audio (no candidates/parts). Usually transient, so it is retried."""


def _extract_audio(resp) -> tuple[bytes, int]:
    """The first inline audio blob in a response; EmptyTTSResponse if there is none."""
    candidates = getattr(resp, "candidates", None) or []
    for cand in candidates:
        content = getattr(cand, "content", None)
        for part in getattr(content, "parts", None) or []:
            blob = getattr(part, "inline_data", None)
            if blob is not None and blob.data:
                return blob.data, _pcm_rate(blob.mime_type)
    reason = getattr(candidates[0], "finish_reason", None) if candidates else "no candidates"
    raise EmptyTTSResponse(f"Gemini TTS returned no audio data (finish_reason: {reason})")


class GeminiTTSProvider(AudioProvider):
    """Synthesizes narration with Gemini native TTS (prebuilt voices + natural-language style)."""

    name = "gemini_tts"

    def __init__(
        self,
        api_key: str,
        model: str = DEFAULT_GEMINI_TTS_MODEL,
        max_retries: int = 4,
    ) -> None:
        from google import genai

        self.model = model
        self.max_retries = max_retries
        self._client = genai.Client(api_key=api_key)

    def _generate_pcm(self, prompt: str, voice: str) -> tuple[bytes, int]:
        from google.genai import types

        config = types.GenerateContentConfig(
            response_modalities=["AUDIO"],
            speech_config=types.SpeechConfig(voice_config=build_voice_config(voice)),
        )
        delay = 4.0
        for attempt in range(self.max_retries + 1):
            try:
                resp = self._client.models.generate_content(
                    model=self.model, contents=prompt, config=config
                )
                return _extract_audio(resp)
            except Exception as exc:  # noqa: BLE001 - SDK raises varied error types
                retryable = isinstance(exc, EmptyTTSResponse) or any(t in str(exc) for t in _RETRYABLE)
                if attempt >= self.max_retries or not retryable:
                    raise
                time.sleep(delay)
                delay *= 2
        raise RuntimeError("unreachable")

    def synthesize_beat(
        self,
        text: str,
        output_path: Path,
        channel_audio: ChannelAudio,
    ) -> SynthesizedBeat:
        prompt = build_tts_prompt(text, channel_audio.gemini_style)
        pcm, rate = self._generate_pcm(prompt, channel_audio.gemini_voice)
        pcm_to_mp3(strip_head_artifact(strip_tail_artifact(pcm, rate), rate), rate, output_path)
        duration_ms = probe_duration_ms(output_path)
        # Gemini returns no timestamps: measure them on the cleaned clip (offsets then match the MP3).
        words, source, duration_ms = self.timed_words(text, output_path, duration_ms)
        return SynthesizedBeat(
            audio_path=output_path,
            duration_ms=duration_ms,
            words=words,
            timing_source=source,
        )
