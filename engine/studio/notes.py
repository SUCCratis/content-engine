"""Per-take delivery notes, computed locally from the audio (free, no network).

Notes are about delivery only: pace, pauses, pitch movement, energy, levels, room
noise, and whether the words match the script. They never comment on accent;
speech-to-speech conversion handles that.

All thresholds are heuristics tuned for a close-mic spoken narration take; they
live in `Thresholds` so they can be adjusted in one place.
"""

from __future__ import annotations

import re
import wave
from dataclasses import asdict, dataclass, field
from difflib import SequenceMatcher
from pathlib import Path

import numpy as np

from engine.audio.word_aligner import AsrWord, align_script_words, spoken_tokens
from engine.models import WordTiming

ANALYSIS_RATE = 16000
FRAME_MS = 20
HOP_MS = 10
FILLERS = {"um", "umm", "uh", "uhh", "uhm", "er", "erm", "ah", "eh", "hmm", "mm", "mhm"}
# Primes Whisper to write fillers out instead of dropping them (it usually omits "uh"/"um").
FILLER_PROMPT = "Umm, uh, so, er, hmm. "
_SENTENCE_END = re.compile(r"[.,;:!?—–)\"']$")


@dataclass(frozen=True)
class Thresholds:
    fast_ratio: float = 1.15
    slow_ratio: float = 0.85
    min_avg_takes: int = 3  # below this, pace is compared with the beat's target instead
    long_pause_ms: int = 650
    long_pause_no_words_ms: int = 900
    monotone_st: float = 1.6  # pitch standard deviation in semitones
    flat_end_st: float = 1.0
    energy_drop_db: float = 6.0
    clip_ratio: float = 0.0005
    quiet_peak_db: float = -24.0
    noise_floor_db: float = -52.0
    hum_ratio_db: float = 15.0
    unscripted_voice_ms: int = 450


T = Thresholds()


@dataclass
class TakeMetrics:
    duration_ms: int = 0
    speech_start_ms: int = 0
    speech_end_ms: int = 0
    words: int = 0
    wpm: float | None = None
    target_wpm: float | None = None
    long_pauses: list[tuple[str, int]] = field(default_factory=list)
    pitch_std_st: float | None = None
    end_pitch_std_st: float | None = None
    energy_drop_db: float | None = None
    clip_ratio: float = 0.0
    peak_db: float = -120.0
    noise_floor_db: float = -120.0
    hum_hz: int | None = None
    missed: list[str] = field(default_factory=list)
    extra: list[str] = field(default_factory=list)
    swapped: list[tuple[str, str]] = field(default_factory=list)  # (said, script)
    fillers: list[str] = field(default_factory=list)
    unscripted_voice_ms: int = 0
    script_checked: bool = False

    def to_dict(self) -> dict:
        return asdict(self)


# ---- audio helpers ---------------------------------------------------------
def read_wav_mono(path: Path) -> tuple[np.ndarray, int]:
    """PCM WAV -> float32 mono in [-1, 1]; other formats are decoded with ffmpeg."""
    try:
        with wave.open(str(path), "rb") as w:
            sr, ch, sw, n = w.getframerate(), w.getnchannels(), w.getsampwidth(), w.getnframes()
            raw = w.readframes(n)
        if sw == 2:
            x = np.frombuffer(raw, np.int16).astype(np.float32) / 32768.0
        elif sw == 4:
            x = np.frombuffer(raw, np.int32).astype(np.float32) / 2147483648.0
        else:
            raise wave.Error("unsupported sample width")
        if ch > 1:
            x = x.reshape(-1, ch).mean(axis=1)
        return x, sr
    except (wave.Error, EOFError):
        import subprocess

        raw = subprocess.run(
            ["ffmpeg", "-v", "error", "-i", str(path), "-f", "s16le", "-ac", "1", "-ar", "48000", "-"],
            capture_output=True,
            check=True,
        ).stdout
        return np.frombuffer(raw, np.int16).astype(np.float32) / 32768.0, 48000


def write_wav_mono(path: Path, x: np.ndarray, sr: int) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    pcm = (np.clip(x, -1.0, 1.0) * 32767.0).astype(np.int16)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes(pcm.tobytes())


def _resample(x: np.ndarray, sr: int, target: int) -> np.ndarray:
    if sr == target or len(x) == 0:
        return x
    if sr % target == 0:
        k = sr // target
        n = len(x) // k
        return x[: n * k].reshape(n, k).mean(axis=1)
    t_new = np.arange(int(len(x) * target / sr)) / target
    return np.interp(t_new, np.arange(len(x)) / sr, x).astype(np.float32)


def frame_db(x: np.ndarray, sr: int) -> np.ndarray:
    """RMS dBFS per FRAME_MS window, hopped every HOP_MS."""
    win, hop = sr * FRAME_MS // 1000, sr * HOP_MS // 1000
    if len(x) < win:
        return np.array([20 * np.log10(np.sqrt(np.mean(x**2)) + 1e-9)]) if len(x) else np.array([])
    n = 1 + (len(x) - win) // hop
    idx = np.arange(win)[None, :] + hop * np.arange(n)[:, None]
    rms = np.sqrt((x[idx] ** 2).mean(axis=1))
    return 20 * np.log10(rms + 1e-9)


def _pitch_track(x: np.ndarray, sr: int, voiced: np.ndarray) -> np.ndarray:
    """F0 (Hz) for voiced frames by autocorrelation, 70-350 Hz; 0 where unvoiced/unsure."""
    win, hop = sr * 40 // 1000, sr * HOP_MS // 1000
    lo, hi = int(sr / 350), int(sr / 70)
    f0 = np.zeros(len(voiced))
    for i in np.flatnonzero(voiced):
        seg = x[i * hop : i * hop + win]
        if len(seg) < win:
            break
        seg = (seg - seg.mean()) * np.hanning(win)
        spec = np.fft.rfft(seg, 2 * win)
        ac = np.fft.irfft(np.abs(spec) ** 2)[: hi + 1]
        if ac[0] <= 0:
            continue
        lag = lo + int(np.argmax(ac[lo : hi + 1]))
        if ac[lag] / ac[0] > 0.35:
            f0[i] = sr / lag
    return f0


def _semitone_std(f0: np.ndarray) -> float | None:
    v = f0[f0 > 0]
    if len(v) < 15:
        return None
    st = 12 * np.log2(v / np.median(v))
    # Drop octave errors from the autocorrelation picker.
    st = st[np.abs(st) < 9]
    return float(np.std(st)) if len(st) >= 15 else None


def _hum(x: np.ndarray, sr: int, quiet: np.ndarray) -> int | None:
    """50/60 Hz mains hum in the quiet frames (needs >= 0.4 s of them)."""
    hop = sr * HOP_MS // 1000
    idx = np.flatnonzero(quiet)
    if len(idx) * HOP_MS < 400:
        return None
    seg = np.concatenate([x[i * hop : (i + 1) * hop] for i in idx])
    if np.sqrt(np.mean(seg**2)) < 10 ** (-75 / 20):
        return None  # digital silence / gated input: nothing to hear
    spec = np.abs(np.fft.rfft(seg * np.hanning(len(seg)))) ** 2
    freqs = np.fft.rfftfreq(len(seg), 1 / sr)
    band = (freqs > 30) & (freqs < 400)
    if not band.any():
        return None
    base = np.median(spec[band]) + 1e-20
    best = None
    for hz in (50, 60):
        peak = max(
            spec[(freqs > h - 2) & (freqs < h + 2)].max(initial=0.0) for h in (hz, 2 * hz, 3 * hz)
        )
        ratio_db = 10 * np.log10(peak / base + 1e-20)
        if ratio_db >= T.hum_ratio_db and (best is None or ratio_db > best[1]):
            best = (hz, ratio_db)
    return best[0] if best else None


# ---- script accuracy -------------------------------------------------------
def script_diff(
    script_text: str, asr_words: list[AsrWord]
) -> tuple[list[str], list[str], list[tuple[str, str]], list[str]]:
    """(missed script words, extra words, (said, script) swaps, fillers) from a transcript."""
    script_words = script_text.split()
    s_toks, s_owner = [], []
    for wi, w in enumerate(script_words):
        for t in spoken_tokens(w):
            s_toks.append(t)
            s_owner.append(wi)
    a_toks: list[str] = []
    fillers: list[str] = []
    for aw in asr_words:
        for t in spoken_tokens(aw.text):
            if t in FILLERS:
                fillers.append(t)
            else:
                a_toks.append(t)

    def owners(i1: int, i2: int) -> list[str]:
        seen: list[int] = []
        for k in range(i1, i2):
            if s_owner[k] not in seen:
                seen.append(s_owner[k])
        return [re.sub(r"[^\w%$.'-]", "", script_words[i]).strip(".") or script_words[i] for i in seen]

    missed, extra, swapped = [], [], []
    for op, i1, i2, j1, j2 in SequenceMatcher(None, s_toks, a_toks, autojunk=False).get_opcodes():
        if op == "delete":
            missed.extend(owners(i1, i2))
        elif op == "insert":
            extra.extend(a_toks[j1:j2])
        elif op == "replace":
            swapped.append((" ".join(a_toks[j1:j2]), " ".join(owners(i1, i2))))
    return missed, extra, swapped, fillers


# ---- main analysis ---------------------------------------------------------
def analyze_take(
    wav_path: Path,
    script_text: str,
    target_seconds: float | None = None,
    asr_words: list[AsrWord] | None = None,
) -> TakeMetrics:
    """Measure one take. `asr_words` (a Whisper transcript) enables the script and pause checks."""
    x_full, sr_full = read_wav_mono(wav_path)
    m = TakeMetrics(duration_ms=int(len(x_full) * 1000 / max(1, sr_full)))
    if len(x_full) == 0:
        return m

    m.peak_db = float(20 * np.log10(np.max(np.abs(x_full)) + 1e-9))
    m.clip_ratio = float(np.mean(np.abs(x_full) >= 0.995))

    x = _resample(x_full, sr_full, ANALYSIS_RATE)
    db = frame_db(x, ANALYSIS_RATE)
    if len(db) == 0:
        return m
    floor = float(np.percentile(db, 10))
    m.noise_floor_db = floor
    speech_thr = max(floor + 12.0, -55.0)
    voiced = db > speech_thr
    script_words = script_text.split()
    m.words = len(script_words)

    if voiced.any():
        first, last = int(np.argmax(voiced)), len(voiced) - 1 - int(np.argmax(voiced[::-1]))
        m.speech_start_ms, m.speech_end_ms = first * HOP_MS, last * HOP_MS + FRAME_MS
    else:
        return m

    # Words and timings (measured when a transcript is given).
    timings: list[WordTiming] | None = None
    if asr_words:
        m.script_checked = True
        m.missed, m.extra, m.swapped, m.fillers = script_diff(script_text, asr_words)
        clean = [w for w in asr_words if not set(spoken_tokens(w.text)) <= FILLERS]
        timings = align_script_words(script_text, clean, m.duration_ms, min_match_ratio=0.5)

    # Pace.
    if timings:
        span_ms = timings[-1].end_ms - timings[0].start_ms
    else:
        span_ms = m.speech_end_ms - m.speech_start_ms
    if span_ms >= 800 and m.words:
        m.wpm = round(m.words / (span_ms / 60000.0), 1)
    if target_seconds and target_seconds > 0 and m.words:
        m.target_wpm = round(m.words / (target_seconds / 60.0), 1)

    # Mid-sentence pauses.
    if timings:
        for a, b in zip(timings, timings[1:]):
            gap = b.start_ms - a.end_ms
            if gap >= T.long_pause_ms and not _SENTENCE_END.search(a.word):
                m.long_pauses.append((a.word.strip(".,"), int(gap)))
    else:
        run = 0
        for v in voiced[first : last + 1]:
            if not v:
                run += 1
            else:
                if run * HOP_MS >= T.long_pause_no_words_ms:
                    m.long_pauses.append(("", run * HOP_MS))
                run = 0

    # Voice outside any recognised word: often a filler Whisper dropped.
    if asr_words:
        covered = np.zeros(len(voiced), bool)
        for w in asr_words:
            a = max(0, (w.start_ms - 120) // HOP_MS)
            b = min(len(voiced), (w.end_ms + 120) // HOP_MS + 1)
            covered[a:b] = True
        loud = db > max(floor + 20.0, -45.0)
        m.unscripted_voice_ms = int(np.sum(loud[first : last + 1] & ~covered[first : last + 1]) * HOP_MS)

    # Pitch movement.
    f0 = _pitch_track(x, ANALYSIS_RATE, voiced)
    m.pitch_std_st = _semitone_std(f0)
    tail_start = first + int((last - first) * 0.66)
    end_f0 = f0.copy()
    end_f0[:tail_start] = 0
    m.end_pitch_std_st = _semitone_std(end_f0)

    # Energy fade: last quarter of the speech vs its first half.
    v_idx = np.flatnonzero(voiced)
    if len(v_idx) >= 40:
        q = first + int((last - first) * 0.75)
        h = first + int((last - first) * 0.5)
        head = db[v_idx[v_idx <= h]]
        tail = db[v_idx[v_idx >= q]]
        if len(head) and len(tail):
            m.energy_drop_db = round(float(np.mean(head) - np.mean(tail)), 1)

    # Mains hum, measured in the quietest frames at full rate.
    quiet = db <= floor + 3.0
    m.hum_hz = _hum(x_full, sr_full, quiet[: len(x_full) // (sr_full * HOP_MS // 1000)])
    return m


# ---- notes -----------------------------------------------------------------
def note_items(m: TakeMetrics, speaker_avg_wpm: float | None, avg_count: int = 0) -> list[str]:
    """Delivery notes, most important first."""
    items: list[tuple[int, str]] = []
    if m.speech_end_ms <= m.speech_start_ms:
        return ["No speech detected: check the mic input"]
    if m.clip_ratio >= T.clip_ratio:
        items.append((0, "Clipping: lower mic gain"))
    for word in m.missed[:2]:
        items.append((1, f'Missed "{word}"'))
    for said, script in m.swapped[:2]:
        items.append((1, f'Said "{said}" for "{script}"'))
    if m.extra and not m.swapped:
        items.append((2, f'Extra "{" ".join(m.extra[:3])}"'))

    if m.wpm:
        use_avg = speaker_avg_wpm is not None and avg_count >= T.min_avg_takes
        ref = speaker_avg_wpm if use_avg else m.target_wpm
        if ref:
            refs = []
            if use_avg:
                refs.append(f"yours avg {speaker_avg_wpm:.0f}")
            if m.target_wpm:
                refs.append(f"beat {m.target_wpm:.0f}")
            ctx = f" ({', '.join(refs)})" if refs else ""
            if m.wpm > ref * T.fast_ratio:
                items.append((1, f"Fast: {m.wpm:.0f} wpm{ctx}"))
            elif m.wpm < ref * T.slow_ratio:
                items.append((2, f"Slow: {m.wpm:.0f} wpm{ctx}"))

    if m.long_pauses:
        word, ms = max(m.long_pauses, key=lambda p: p[1])
        where = f' after "{word}"' if word else ""
        items.append((2, f"Long pause{where} ({ms / 1000:.1f}s)"))
    if m.fillers:
        items.append((2, f'Filler "{m.fillers[0]}"' + (f" ×{len(m.fillers)}" if len(m.fillers) > 1 else "")))
    elif m.unscripted_voice_ms >= T.unscripted_voice_ms:
        items.append((3, f"Possible filler/extra sound (~{m.unscripted_voice_ms / 1000:.1f}s)"))
    if m.pitch_std_st is not None and m.pitch_std_st < T.monotone_st:
        items.append((2, "Monotone: vary pitch more"))
    elif m.end_pitch_std_st is not None and m.end_pitch_std_st < T.flat_end_st:
        items.append((3, "Flat last sentence"))
    if m.energy_drop_db is not None and m.energy_drop_db >= T.energy_drop_db:
        items.append((3, f"Energy fades at the end (-{m.energy_drop_db:.0f} dB)"))
    if m.hum_hz:
        items.append((3, f"Mains hum ({m.hum_hz} Hz)"))
    elif m.noise_floor_db > T.noise_floor_db:
        items.append((4, f"Noisy room (floor {m.noise_floor_db:.0f} dB)"))
    if m.peak_db < T.quiet_peak_db:
        items.append((4, f"Quiet: peak {m.peak_db:.0f} dB, raise gain"))
    return [text for _, text in sorted(items, key=lambda t: t[0])]


def format_notes(
    m: TakeMetrics,
    speaker_avg_wpm: float | None = None,
    avg_count: int = 0,
    max_lines: int = 2,
    line_chars: int = 72,
) -> list[str]:
    """At most `max_lines` short lines, items joined with ' · '."""
    items = note_items(m, speaker_avg_wpm, avg_count)
    if not items:
        pace = f" · {m.wpm:.0f} wpm" if m.wpm else ""
        check = "" if m.script_checked else " · script not checked"
        return [f"Clean take{pace}{check}"]
    lines: list[str] = []
    cur = ""
    for it in items:
        cand = f"{cur} · {it}" if cur else it
        if cur and len(cand) > line_chars:
            lines.append(cur)
            if len(lines) == max_lines:
                return lines
            cur = it
        else:
            cur = cand
    if cur and len(lines) < max_lines:
        lines.append(cur)
    return lines
