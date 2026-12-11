"""Paragraph mode: one take covering 3-4 beats, split into per-beat takes with Whisper word timings."""

from __future__ import annotations

from pathlib import Path

import numpy as np

from engine.audio.word_aligner import AsrWord, align_script_words
from engine.studio.notes import HOP_MS, frame_db, read_wav_mono, write_wav_mono

# Silence kept on each side of a cut so word onsets/decays survive.
EDGE_PAD_MS = 120


def split_points_ms(
    beat_texts: list[str], asr_words: list[AsrWord], duration_ms: int, db: np.ndarray | None = None
) -> list[int]:
    """Cut positions (ms) between consecutive beats: the quietest moment between the
    last word of one beat and the first word of the next."""
    joined = " ".join(t.strip() for t in beat_texts)
    timings = align_script_words(joined, asr_words, duration_ms, min_match_ratio=0.5)
    if timings is None:
        raise ValueError(
            "The paragraph take matched under half of the script; record it again or record beat by beat."
        )
    cuts: list[int] = []
    idx = 0
    for text in beat_texts[:-1]:
        idx += len(text.split())
        end_prev, start_next = timings[idx - 1].end_ms, timings[idx].start_ms
        cut = (end_prev + start_next) // 2
        if db is not None and start_next - end_prev > 2 * HOP_MS:
            a, b = end_prev // HOP_MS, max(end_prev // HOP_MS + 1, start_next // HOP_MS)
            window = db[a:b]
            if len(window):
                # Middle of the quietest stretch (within 1 dB of the minimum), not its first frame.
                quiet = np.flatnonzero(window <= window.min() + 1.0)
                cut = int((a + int(quiet[len(quiet) // 2])) * HOP_MS)
        cuts.append(cut)
    return cuts


def split_paragraph_take(
    wav_path: Path,
    beat_ids: list[str],
    beat_texts: list[str],
    asr_words: list[AsrWord],
    out_dir: Path,
) -> list[Path]:
    """Write `<out_dir>/<beat_id>.wav` for each beat of a paragraph take."""
    if len(beat_ids) != len(beat_texts) or not beat_ids:
        raise ValueError("beat_ids and beat_texts must be the same non-empty length")
    x, sr = read_wav_mono(wav_path)
    duration_ms = int(len(x) * 1000 / sr)
    db = frame_db(x, sr)
    cuts = split_points_ms(beat_texts, asr_words, duration_ms, db)
    bounds = [0] + cuts + [duration_ms]
    out: list[Path] = []
    for k, bid in enumerate(beat_ids):
        a = max(0, bounds[k] - (EDGE_PAD_MS if k else 0))
        b = min(duration_ms, bounds[k + 1] + (EDGE_PAD_MS if k < len(beat_ids) - 1 else 0))
        seg = x[int(a * sr / 1000) : int(b * sr / 1000)].copy()
        fade = min(len(seg) // 4, int(sr * 0.01))
        if fade > 0:
            seg[:fade] *= np.linspace(0, 1, fade)
            seg[-fade:] *= np.linspace(1, 0, fade)
        p = Path(out_dir) / f"{bid}.wav"
        write_wav_mono(p, seg, sr)
        out.append(p)
    return out
