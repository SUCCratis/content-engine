"""Word-level timing for narration that arrives without timestamps (Gemini TTS, local recordings).

A local Whisper model (faster-whisper) transcribes the finished beat clip with word
timestamps; those words are then matched back onto the *script* words, so the output
keeps the exact script tokens the Cue Aligner searches for (e.g. "22.6%"), only with
measured times. Script words Whisper missed are interpolated between their matched
neighbours. If too few words match, the caller falls back to proportional timing.
"""

from __future__ import annotations

import logging
import re
from dataclasses import dataclass
from difflib import SequenceMatcher
from pathlib import Path

from engine.audio.cue_aligner import _ONES, _int_to_words
from engine.models import WordTiming

logger = logging.getLogger(__name__)

# Below this share of matched script tokens the transcript is not trusted.
MIN_MATCH_RATIO = 0.6


@dataclass(frozen=True)
class AsrWord:
    """One recognised word with its time span in milliseconds."""

    text: str
    start_ms: int
    end_ms: int


def spoken_tokens(word: str) -> list[str]:
    """Normalise a written word to the tokens a listener hears ("22.6%" -> twenty two point six percent)."""
    cleaned = word.replace("$", "").replace(",", "").lower()
    out: list[str] = []
    for tok in re.findall(r"\d+\.\d+|\d+|%|[a-z]+", cleaned):
        if tok == "%":
            out.append("percent")
        elif "." in tok:
            whole, frac = tok.split(".", 1)
            out.extend(_number_words(whole) + ["point"] + [_ONES[int(d)] for d in frac])
        elif tok.isdigit():
            out.extend(_number_words(tok))
        else:
            out.append(tok)
    return out


def _number_words(digits: str) -> list[str]:
    n = int(digits)
    return _int_to_words(n) if n < 1_000_000 else [digits]


def align_script_words(
    script_text: str,
    asr_words: list[AsrWord],
    duration_ms: int,
    min_match_ratio: float = MIN_MATCH_RATIO,
) -> list[WordTiming] | None:
    """Time every script word from ASR words; None when the transcript matches too little."""
    script_words = script_text.split()
    if not script_words:
        return []

    s_toks: list[str] = []
    s_owner: list[int] = []
    for wi, w in enumerate(script_words):
        for t in spoken_tokens(w):
            s_toks.append(t)
            s_owner.append(wi)

    a_toks: list[str] = []
    a_span: list[tuple[int, int]] = []
    for aw in asr_words:
        toks = spoken_tokens(aw.text)
        if not toks:
            continue
        step = max(0, aw.end_ms - aw.start_ms) / len(toks)
        for k, t in enumerate(toks):
            a_toks.append(t)
            a_span.append((int(aw.start_ms + k * step), int(aw.start_ms + (k + 1) * step)))

    if not s_toks or not a_toks:
        return None

    anchors: dict[int, list[int]] = {}
    matched = 0
    for block in SequenceMatcher(None, s_toks, a_toks, autojunk=False).get_matching_blocks():
        for k in range(block.size):
            wi = s_owner[block.a + k]
            st, en = a_span[block.b + k]
            if wi in anchors:
                anchors[wi][0] = min(anchors[wi][0], st)
                anchors[wi][1] = max(anchors[wi][1], en)
            else:
                anchors[wi] = [st, en]
            matched += 1

    if matched / len(s_toks) < min_match_ratio:
        return None

    return _fill_gaps(script_words, anchors, duration_ms)


def _fill_gaps(
    script_words: list[str],
    anchors: dict[int, list[int]],
    duration_ms: int,
) -> list[WordTiming]:
    """Interpolate unmatched words between matched neighbours by character weight; keep times monotonic."""
    n = len(script_words)
    spans: list[list[int] | None] = [anchors.get(i) for i in range(n)]

    i = 0
    while i < n:
        if spans[i] is not None:
            i += 1
            continue
        j = i
        while j < n and spans[j] is None:
            j += 1
        left = spans[i - 1][1] if i > 0 else 0
        right = spans[j][0] if j < n else duration_ms
        right = max(right, left)
        weights = [max(2, len(script_words[k])) for k in range(i, j)]
        total = sum(weights)
        cursor = float(left)
        for k, wt in zip(range(i, j), weights):
            nxt = cursor + (right - left) * wt / total
            spans[k] = [int(round(cursor)), int(round(nxt))]
            cursor = nxt
        i = j

    timings: list[WordTiming] = []
    prev_start = 0
    for w, span in zip(script_words, spans):
        assert span is not None
        start = min(max(span[0], prev_start), duration_ms)
        end = min(max(span[1], start + 1), max(duration_ms, start + 1))
        timings.append(WordTiming(word=w, start_ms=start, end_ms=end))
        prev_start = start
    return timings


class WhisperWordAligner:
    """Measures word times with a local faster-whisper model (loaded once, on first use)."""

    def __init__(self, model_size: str = "base.en", device: str = "cpu") -> None:
        self.model_size = model_size
        self.device = device
        self._model = None

    def _load(self):
        if self._model is None:
            import os

            # Windows without Developer Mode can't symlink the HF cache; it copies instead, which is fine.
            os.environ.setdefault("HF_HUB_DISABLE_SYMLINKS_WARNING", "1")
            from faster_whisper import WhisperModel

            compute = "int8" if self.device == "cpu" else "float16"
            self._model = WhisperModel(self.model_size, device=self.device, compute_type=compute)
        return self._model

    def transcribe(self, audio_path: Path, script_text: str = "") -> list[AsrWord]:
        segments, _info = self._load().transcribe(
            str(audio_path),
            language="en",
            word_timestamps=True,
            beam_size=5,
            vad_filter=False,
            condition_on_previous_text=False,
            # The script biases spellings of names/numbers; it is never copied into the output.
            initial_prompt=script_text[:800] or None,
        )
        words: list[AsrWord] = []
        for seg in segments:
            for w in seg.words or []:
                words.append(
                    AsrWord(
                        text=w.word.strip(),
                        start_ms=int(round(w.start * 1000)),
                        end_ms=int(round(w.end * 1000)),
                    )
                )
        return words

    def align(self, script_text: str, audio_path: Path, duration_ms: int) -> list[WordTiming] | None:
        asr = self.transcribe(audio_path, script_text)
        timings = align_script_words(script_text, asr, duration_ms)
        if timings is None:
            logger.warning(
                "Whisper transcript of %s matched under %.0f%% of the script; using proportional timing.",
                audio_path.name,
                MIN_MATCH_RATIO * 100,
            )
        return timings


def _db_track(audio_path: Path, rate: int = 24000) -> list[float]:
    """10 ms RMS loudness (dBFS) of an audio file, decoded with ffmpeg."""
    import subprocess

    import numpy as np

    raw = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", str(audio_path), "-f", "s16le", "-ac", "1", "-ar", str(rate), "-"],
        capture_output=True,
        check=True,
    ).stdout
    x = np.frombuffer(raw, np.int16).astype(np.float32) / 32768.0
    win = rate // 100
    n = len(x) // win
    if n == 0:
        return []
    return list(20 * np.log10(np.sqrt((x[: n * win].reshape(n, win) ** 2).mean(axis=1)) + 1e-9))


def find_unscripted_tail(
    db: list[float],
    last_word_end_ms: int,
    silence_db: float = -50.0,
    min_silence_ms: int = 200,
    speech_db: float = -35.0,
    min_speech_ms: int = 80,
    keep_ms: int = 150,
) -> int | None:
    """Where to cut a clip whose voice starts talking again after the script ended.

    Gemini occasionally keeps going past the script ("...never broke. Except the...").
    Whisper, primed with the script, tends to leave those words out, so this looks at
    loudness instead: after the last script word, a real pause (>= min_silence_ms below
    silence_db) followed by sustained speech (>= min_speech_ms above speech_db) means
    unscripted audio. The cut lands keep_ms into the pause, so the last word's natural
    decay stays. No pause before the extra speech -> None (never cut into the script).
    """
    k = max(0, last_word_end_ms // 10)
    need_sil = min_silence_ms // 10
    need_sp = min_speech_ms // 10
    n = len(db)

    # First pause after the last word.
    sil_start = None
    run = 0
    i = k
    while i < n:
        run = run + 1 if db[i] < silence_db else 0
        if run >= need_sil:
            sil_start = i - run + 1
            break
        i += 1
    if sil_start is None:
        return None

    # Sustained speech after that pause?
    run = 0
    for j in range(sil_start + need_sil, n):
        run = run + 1 if db[j] > speech_db else 0
        if run >= need_sp:
            return (sil_start + keep_ms // 10) * 10
    return None


def trim_audio(audio_path: Path, cut_ms: int, fade_ms: int = 30) -> None:
    """Cut an MP3 at cut_ms with a short fade-out, in place."""
    import subprocess

    tmp = audio_path.with_name(audio_path.stem + ".trim" + audio_path.suffix)
    cut_s = cut_ms / 1000.0
    fade_start = max(0.0, cut_s - fade_ms / 1000.0)
    subprocess.run(
        [
            "ffmpeg", "-y", "-loglevel", "error", "-i", str(audio_path),
            "-t", f"{cut_s:.3f}",
            "-af", f"afade=t=out:st={fade_start:.3f}:d={fade_ms / 1000.0:.3f}",
            "-codec:a", "libmp3lame", "-b:a", "192k", str(tmp),
        ],
        capture_output=True,
        check=True,
    )
    tmp.replace(audio_path)


def faster_whisper_available() -> bool:
    try:
        import faster_whisper  # noqa: F401
    except ImportError:
        return False
    return True
