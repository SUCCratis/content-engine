"""Aligns synthesized narration with tiered pauses, SHA-256 beat audio cache, and cue frames."""

from __future__ import annotations

import hashlib
import json
import math
import shutil
import subprocess
from pathlib import Path

from engine.audio.base import AudioProvider, SynthesizedBeat, probe_duration_ms
from engine.audio.cue_aligner import align_storyboard_cues
from engine.models import Beat, ChannelAudio, Storyboard, WordTiming


def _beat_cache_key(provider_name: str, channel_audio: ChannelAudio, text: str) -> str:
    if provider_name == "elevenlabs":
        voice = channel_audio.elevenlabs_voice_id
    elif provider_name == "gemini_tts":
        # "edgefix5": beats cached before the current start-click and end-burst cleanup must be regenerated.
        voice = f"{channel_audio.gemini_voice}|{channel_audio.gemini_style}|edgefix5"
    else:
        voice = channel_audio.edge_voice
    raw = f"{provider_name}|{voice}|{channel_audio.rate}|{text.strip()}"
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()[:16]


def synthesize_beat_cached(
    provider: AudioProvider,
    text: str,
    output_path: Path,
    channel_audio: ChannelAudio,
    cache_dir: Path,
) -> SynthesizedBeat:
    """Synthesize a beat with SHA-256 disk caching so unchanged scripts never re-spend TTS credits."""
    cache_dir.mkdir(parents=True, exist_ok=True)
    key = _beat_cache_key(provider.name, channel_audio, text)
    cached_mp3 = cache_dir / f"{key}.mp3"
    cached_meta = cache_dir / f"{key}.words.json"

    if cached_mp3.exists() and cached_meta.exists():
        output_path.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(cached_mp3, output_path)
        meta = json.loads(cached_meta.read_text(encoding="utf-8"))
        words = [WordTiming.model_validate(w) for w in meta.get("words", [])]
        return SynthesizedBeat(
            audio_path=output_path,
            duration_ms=int(meta["duration_ms"]),
            words=words,
        )

    synth = provider.synthesize_beat(
        text=text,
        output_path=output_path,
        channel_audio=channel_audio,
    )
    shutil.copy2(output_path, cached_mp3)
    cached_meta.write_text(
        json.dumps(
            {
                "duration_ms": synth.duration_ms,
                "words": [w.model_dump(mode="json") for w in synth.words],
            },
            indent=2,
        ),
        encoding="utf-8",
    )
    return synth


def _create_silence_mp3(out_path: Path, duration_ms: int) -> None:
    dur_s = max(0.05, duration_ms / 1000.0)
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-f",
            "lavfi",
            "-i",
            "anullsrc=r=44100:cl=stereo",
            "-t",
            f"{dur_s:.3f}",
            "-c:a",
            "libmp3lame",
            "-b:a",
            "192k",
            str(out_path),
        ],
        capture_output=True,
        check=True,
    )


def _concat_mp3s(parts: list[Path], out_mp3: Path) -> None:
    out_mp3.parent.mkdir(parents=True, exist_ok=True)
    concat_txt = out_mp3.parent / f"{out_mp3.stem}_concat.txt"
    lines = []
    for p in parts:
        safe = str(p.resolve()).replace("'", "'\\''")
        lines.append(f"file '{safe}'")
    concat_txt.write_text("\n".join(lines), encoding="utf-8")

    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-f",
            "concat",
            "-safe",
            "0",
            "-i",
            str(concat_txt),
            "-ar",
            "44100",
            "-ac",
            "2",
            "-c:a",
            "libmp3lame",
            "-b:a",
            "192k",
            str(out_mp3),
        ],
        capture_output=True,
        check=True,
    )


def align_beats_to_frames(
    beats: list[Beat],
    synth_results: list[SynthesizedBeat],
    fps: int = 30,
) -> tuple[list[Beat], int, list[tuple[int, int]]]:
    """Compute exact 30fps frame offsets, word frames, and active speech intervals using tiered pauses."""
    aligned: list[Beat] = []
    speech_intervals: list[tuple[int, int]] = []
    cursor_ms = 0

    for beat, synth in zip(beats, synth_results):
        pause_ms = max(120, int(beat.pause_after_ms))
        beat_span_ms = synth.duration_ms + pause_ms

        start_frame = int(round((cursor_ms / 1000.0) * fps))
        speech_end_frame = int(round(((cursor_ms + synth.duration_ms) / 1000.0) * fps))
        end_ms_total = cursor_ms + beat_span_ms
        end_frame = int(math.ceil((end_ms_total / 1000.0) * fps))
        duration_frames = max(30, end_frame - start_frame)

        speech_intervals.append((start_frame, max(start_frame + 1, speech_end_frame)))

        synced_words: list[WordTiming] = []
        for wt in synth.words:
            abs_start_ms = cursor_ms + wt.start_ms
            abs_end_ms = cursor_ms + wt.end_ms
            sf = int(round((abs_start_ms / 1000.0) * fps))
            ef = max(sf + 1, int(round((abs_end_ms / 1000.0) * fps)))
            synced_words.append(
                WordTiming(
                    word=wt.word,
                    start_ms=abs_start_ms,
                    end_ms=abs_end_ms,
                    start_frame=sf,
                    end_frame=ef,
                )
            )

        aligned.append(
            beat.model_copy(
                update={
                    "start_frame": start_frame,
                    "duration_frames": duration_frames,
                    "words": synced_words,
                }
            )
        )
        cursor_ms = end_ms_total

    total_frames = max(
        90,
        aligned[-1].start_frame + aligned[-1].duration_frames if aligned else 90,
    )
    return aligned, total_frames, speech_intervals


def build_audio_and_timeline(
    storyboard: Storyboard,
    provider: AudioProvider,
    work_dir: Path,
    strict_cues: bool = False,
) -> tuple[Storyboard, Path, list[str]]:
    """Synthesize every beat with SHA-256 caching, concatenate tiered-pause narration, and align cues."""
    work_dir = Path(work_dir)
    beats_dir = work_dir / "beats"
    cache_dir = work_dir / "cache"
    beats_dir.mkdir(parents=True, exist_ok=True)

    pause_cache: dict[int, Path] = {}
    synth_results: list[SynthesizedBeat] = []
    full_parts: list[Path] = []

    for idx, beat in enumerate(storyboard.beats):
        beat_mp3 = beats_dir / f"beat_{idx + 1:02d}_{beat.id}.mp3"
        synth = synthesize_beat_cached(
            provider=provider,
            text=beat.narration,
            output_path=beat_mp3,
            channel_audio=storyboard.channel_profile.audio,
            cache_dir=cache_dir,
        )
        synth_results.append(synth)
        full_parts.append(beat_mp3)

        pause_ms = max(120, int(beat.pause_after_ms))
        if pause_ms not in pause_cache:
            p_path = beats_dir / f"pause_{pause_ms}ms.mp3"
            _create_silence_mp3(p_path, pause_ms)
            pause_cache[pause_ms] = p_path
        full_parts.append(pause_cache[pause_ms])

    # Append a clean 800ms settle tail after the final beat for visual settle & music fade-out
    tail_ms = 800
    tail_path = beats_dir / f"pause_{tail_ms}ms.mp3"
    if not tail_path.exists():
        _create_silence_mp3(tail_path, tail_ms)
    full_parts.append(tail_path)

    full_narration = work_dir / "narration.mp3"
    _concat_mp3s(full_parts, full_narration)

    aligned_beats, total_frames, speech_intervals = align_beats_to_frames(
        storyboard.beats,
        synth_results,
        fps=storyboard.fps,
    )
    actual_full_frames = int(
        math.ceil((probe_duration_ms(full_narration) / 1000.0) * storyboard.fps)
    )
    total_frames = max(total_frames + int(round((tail_ms / 1000.0) * storyboard.fps)), actual_full_frames)
    if aligned_beats:
        last_b = aligned_beats[-1]
        extended_dur = max(last_b.duration_frames, total_frames - last_b.start_frame)
        aligned_beats[-1] = last_b.model_copy(update={"duration_frames": extended_dur})

    timed_sb = storyboard.model_copy(
        update={
            "beats": aligned_beats,
            "total_frames": total_frames,
            "speech_intervals": speech_intervals,
        }
    )
    cued_sb, cue_warnings = align_storyboard_cues(timed_sb, strict=strict_cues)
    return cued_sb, full_narration, cue_warnings
