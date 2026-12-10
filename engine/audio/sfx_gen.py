"""Procedural royalty-free restrained editorial SFX & warm ambient music bed generator using NumPy."""

from __future__ import annotations

import wave
from pathlib import Path

import numpy as np

SAMPLE_RATE = 44100


def _write_wav_mono(path: Path, samples: np.ndarray) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    clipped = np.clip(samples, -0.95, 0.95)
    pcm = (clipped * 32767.0).astype(np.int16)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SAMPLE_RATE)
        wf.writeframes(pcm.tobytes())


def _write_wav_stereo(path: Path, left: np.ndarray, right: np.ndarray) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    interleaved = np.empty(left.size * 2, dtype=np.float64)
    interleaved[0::2] = np.clip(left, -0.95, 0.95)
    interleaved[1::2] = np.clip(right, -0.95, 0.95)
    pcm = (interleaved * 32767.0).astype(np.int16)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SAMPLE_RATE)
        wf.writeframes(pcm.tobytes())


def _gen_whoosh(dur: float = 0.28) -> np.ndarray:
    n = int(SAMPLE_RATE * dur)
    t = np.linspace(0, dur, n, endpoint=False)
    rng = np.random.default_rng(42)
    noise = rng.normal(0.0, 1.0, n)
    kernel = np.ones(48) / 48.0
    smooth = np.convolve(noise, kernel, mode="same")
    env = np.sin(np.pi * t / dur) ** 1.8
    return 0.28 * smooth * env


def _gen_pop(dur: float = 0.09) -> np.ndarray:
    n = int(SAMPLE_RATE * dur)
    t = np.linspace(0, dur, n, endpoint=False)
    freq = 360 * np.exp(-22 * t) + 120
    env = np.exp(-32 * t)
    return 0.30 * np.sin(2 * np.pi * freq * t) * env


def _gen_tick(dur: float = 0.04) -> np.ndarray:
    """Restrained print-editorial mechanical tick (muted, non-bloop)."""
    n = int(SAMPLE_RATE * dur)
    t = np.linspace(0, dur, n, endpoint=False)
    env = np.exp(-95 * t)
    return 0.28 * (np.sin(2 * np.pi * 880 * t) + 0.25 * np.sin(2 * np.pi * 1760 * t)) * env


def _gen_soft_click(dur: float = 0.038) -> np.ndarray:
    """Subtle muted camera-shutter / typewriter tap."""
    n = int(SAMPLE_RATE * dur)
    t = np.linspace(0, dur, n, endpoint=False)
    rng = np.random.default_rng(7)
    noise = np.convolve(rng.normal(0.0, 1.0, n), np.ones(14) / 14.0, mode="same")
    body = np.sin(2 * np.pi * 520 * t)
    env = np.exp(-110 * t)
    return 0.26 * (0.65 * body + 0.35 * noise) * env


def _gen_paper_slide(dur: float = 0.22) -> np.ndarray:
    """Soft tactile newsprint/card slide brush."""
    n = int(SAMPLE_RATE * dur)
    t = np.linspace(0, dur, n, endpoint=False)
    rng = np.random.default_rng(19)
    raw = rng.normal(0.0, 1.0, n)
    # Band-pass via difference of two moving averages (removes harsh hiss & rumble)
    fast = np.convolve(raw, np.ones(18) / 18.0, mode="same")
    slow = np.convolve(raw, np.ones(90) / 90.0, mode="same")
    band = fast - slow
    env = (np.sin(np.pi * t / dur) ** 1.4) * np.exp(-2.2 * t / dur)
    return 0.42 * band * env


def _gen_thud(dur: float = 0.32) -> np.ndarray:
    """Warm low-end editorial thump for stat reveals."""
    n = int(SAMPLE_RATE * dur)
    t = np.linspace(0, dur, n, endpoint=False)
    sub = np.sin(2 * np.pi * (74 * np.exp(-8 * t) + 42) * t) * np.exp(-8.5 * t)
    return 0.40 * sub


def _gen_riser(dur: float = 0.55) -> np.ndarray:
    n = int(SAMPLE_RATE * dur)
    t = np.linspace(0, dur, n, endpoint=False)
    phase = 2 * np.pi * (110 * t + 140 * (t ** 2))
    env = (t / dur) ** 1.8 * np.exp(-2.2 * np.maximum(0, t - dur * 0.82))
    return 0.24 * np.sin(phase) * env


def _gen_impact(dur: float = 0.40) -> np.ndarray:
    """Muted low editorial thud for major numeric reveals."""
    n = int(SAMPLE_RATE * dur)
    t = np.linspace(0, dur, n, endpoint=False)
    sub = np.sin(2 * np.pi * (86 * np.exp(-7 * t) + 44) * t) * np.exp(-7.0 * t)
    click = np.sin(2 * np.pi * 340 * t) * np.exp(-60 * t)
    return 0.42 * (sub + 0.20 * click)


def ensure_sfx_library(sfx_dir: Path) -> Path:
    """Generate restrained cue-synced procedural editorial SFX WAVs."""
    sfx_dir = Path(sfx_dir)
    generators = {
        "whoosh.wav": _gen_whoosh,
        "pop.wav": _gen_pop,
        "tick.wav": _gen_tick,
        "soft_click.wav": _gen_soft_click,
        "paper_slide.wav": _gen_paper_slide,
        "thud.wav": _gen_thud,
        "riser.wav": _gen_riser,
        "impact.wav": _gen_impact,
    }
    for fname, fn in generators.items():
        target = sfx_dir / fname
        if not target.exists():
            _write_wav_mono(target, fn())
    return sfx_dir


def ensure_ambient_music_bed(out_path: Path, duration_sec: float = 64.0) -> Path:
    """Generate & cache a seamless, multi-chord warm editorial ambient progression WAV."""
    out_path = Path(out_path)
    if out_path.exists() and out_path.stat().st_size > 4096:
        return out_path

    n = max(1, int(SAMPLE_RATE * duration_sec))
    t = np.linspace(0.0, duration_sec, n, endpoint=False)

    # 4-chord documentary progression: Dm9 -> Bbmaj7 -> Gm9 -> Asus4/A
    chords: list[list[tuple[float, float]]] = [
        [(73.42, 0.34), (110.00, 0.25), (146.83, 0.22), (174.61, 0.16), (261.63, 0.09), (329.63, 0.06)],
        [(58.27, 0.34), (116.54, 0.25), (146.83, 0.22), (174.61, 0.16), (220.00, 0.10), (293.66, 0.06)],
        [(98.00, 0.32), (116.54, 0.23), (146.83, 0.21), (174.61, 0.16), (220.00, 0.10), (293.66, 0.05)],
        [(55.00, 0.34), (110.00, 0.25), (146.83, 0.22), (164.81, 0.15), (220.00, 0.10), (261.63, 0.06)],
    ]
    num_chords = len(chords)
    seg_dur = duration_sec / num_chords
    xfade_sec = min(1.8, seg_dur * 0.28)

    def _q(hz: float) -> float:
        return max(1, round(hz * duration_sec)) / duration_sec

    left = np.zeros(n, dtype=np.float64)
    right = np.zeros(n, dtype=np.float64)

    for c_idx, voices in enumerate(chords):
        # Smooth circular cosine envelope so chords crossfade seamlessly across boundaries (including wrap at t=0/T)
        center = (c_idx + 0.5) * seg_dur
        raw_dist = np.abs(t - center)
        wrap_dist = np.minimum(raw_dist, duration_sec - raw_dist)
        half_span = 0.5 * seg_dur
        edge = np.clip((half_span + xfade_sec - wrap_dist) / max(1e-6, 2.0 * xfade_sec), 0.0, 1.0)
        chord_env = 0.5 - 0.5 * np.cos(np.pi * edge)

        c_left = np.zeros(n, dtype=np.float64)
        c_right = np.zeros(n, dtype=np.float64)
        for v_idx, (base_hz, amp) in enumerate(voices):
            freq = _q(base_hz)
            phase_off = 0.45 * v_idx + 0.7 * c_idx
            lfo_cycles = 1 + ((v_idx + c_idx) % 3)
            lfo = 0.76 + 0.24 * np.sin(2 * np.pi * (lfo_cycles / duration_sec) * t + phase_off)
            tone = np.sin(2 * np.pi * freq * t + phase_off) + 0.12 * np.sin(2 * np.pi * (2 * freq) * t + phase_off)
            sig = amp * lfo * tone
            pan = 0.5 + (0.14 if (v_idx + c_idx) % 2 == 0 else -0.14)
            c_left += sig * (1.0 - pan)
            c_right += sig * pan

        left += c_left * chord_env
        right += c_right * chord_env

    # Restrained warm low-passed pulse every ~2 seconds for documentary momentum without harshness
    pulse_freq = _q(146.83)
    beat_hz = max(1, round(duration_sec / 2.0)) / duration_sec
    pulse_phase = (t * beat_hz) % 1.0
    pulse_env = np.exp(-6.5 * pulse_phase) * np.sin(np.pi * np.minimum(1.0, pulse_phase * 8.0))
    pulse_sig = 0.075 * np.sin(2 * np.pi * pulse_freq * t) * pulse_env
    left += pulse_sig * 0.48
    right += pulse_sig * 0.52

    # Subtle low-passed warm room tone (no harsh white hiss)
    rng = np.random.default_rng(2026)
    room_l = rng.normal(0.0, 1.0, n)
    room_r = rng.normal(0.0, 1.0, n)
    lp_kernel = np.ones(140) / 140.0
    room_l = np.convolve(room_l, lp_kernel, mode="same")
    room_r = np.convolve(room_r, lp_kernel, mode="same")
    xfade = min(n // 4, int(SAMPLE_RATE * 0.5))
    if xfade > 0:
        ramp = np.linspace(0.0, 1.0, xfade)
        room_l[:xfade] = room_l[:xfade] * ramp + room_l[-xfade:] * (1.0 - ramp)
        room_r[:xfade] = room_r[:xfade] * ramp + room_r[-xfade:] * (1.0 - ramp)

    left = left + 0.09 * room_l
    right = right + 0.09 * room_r

    # Gentle low-pass smoothing pass over final stereo mix for warm editorial feel
    warm_kernel = np.ones(16) / 16.0
    left = np.convolve(left, warm_kernel, mode="same")
    right = np.convolve(right, warm_kernel, mode="same")

    # Normalize to steady -16 dBFS RMS (so Remotion duck volume 0.065 lands cleanly ~-24 dB below voice)
    rms = float(np.sqrt(0.5 * (np.mean(left ** 2) + np.mean(right ** 2)))) + 1e-9
    target_rms = 10 ** (-16.0 / 20.0)
    gain = min(0.40 / (float(max(np.max(np.abs(left)), np.max(np.abs(right)))) + 1e-9), target_rms / rms)
    left *= gain
    right *= gain

    _write_wav_stereo(out_path, left, right)
    return out_path
