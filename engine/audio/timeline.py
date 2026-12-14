"""Aligns synthesized narration with tiered pauses, SHA-256 beat audio cache, and cue frames."""

from __future__ import annotations

import hashlib
import json
import math
import shutil
import subprocess
from pathlib import Path

from engine.audio.base import AudioProvider, SynthesizedBeat, probe_duration_ms, proportional_word_timings
from engine.audio.cue_aligner import align_storyboard_cues
from engine.audio.pacing import plan_pauses
from engine.models import Beat, ChannelAudio, Storyboard, WordTiming


# Bump when word_aligner changes what it does to a clip, so cached clips are re-processed once.
# 2: trims unscripted speech after the last script word.
ALIGN_VERSION = 2


def _beat_cache_key(
    provider_name: str, channel_audio: ChannelAudio, text: str, extra: str = ""
) -> str:
    if provider_name == "elevenlabs":
        a = channel_audio
        voice = (
            f"{a.elevenlabs_voice_id}|{a.elevenlabs_model}|{a.elevenlabs_stability}|"
            f"{a.elevenlabs_similarity}|{a.elevenlabs_style}"
        )
    elif provider_name == "gemini_tts":
        # "edgefix5": beats cached before the current start-click and end-burst cleanup must be regenerated.
        voice = f"{channel_audio.gemini_voice}|{channel_audio.gemini_style}|edgefix5"
    else:
        voice = channel_audio.edge_voice
    raw = f"{provider_name}|{voice}|{channel_audio.rate}|{text.strip()}"
    if extra:
        # Recorded takes: the take's hash + converter, so a re-recorded beat is re-voiced.
        raw += f"|{extra}"
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()[:16]


def beat_channel_audio(channel_audio: ChannelAudio, beat: Beat, idx: int, n_beats: int) -> ChannelAudio:
    """Channel voice for one beat: key beats (opener, last beat, `Voice: key`) use `elevenlabs_key_model`.

    A `Voice:` value other than "key" is taken as an explicit ElevenLabs model id for that beat.
    """
    voice = (beat.voice or "").strip()
    if voice and voice.lower() != "key":
        return channel_audio.model_copy(update={"elevenlabs_model": voice})
    is_key = voice.lower() == "key" or idx == 0 or beat.act == "hook" or idx == n_beats - 1
    if is_key and channel_audio.elevenlabs_key_model:
        return channel_audio.model_copy(update={"elevenlabs_model": channel_audio.elevenlabs_key_model})
    return channel_audio


def synthesize_beat_cached(
    provider: AudioProvider,
    text: str,
    output_path: Path,
    channel_audio: ChannelAudio,
    cache_dir: Path,
) -> SynthesizedBeat:
    """Synthesize a beat with SHA-256 disk caching so unchanged scripts never re-spend TTS credits."""
    cache_dir.mkdir(parents=True, exist_ok=True)
    key = _beat_cache_key(provider.name, channel_audio, text, provider.cache_token())
    cached_mp3 = cache_dir / f"{key}.mp3"
    cached_meta = cache_dir / f"{key}.words.json"

    if cached_mp3.exists() and cached_meta.exists():
        output_path.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(cached_mp3, output_path)
        meta = json.loads(cached_meta.read_text(encoding="utf-8"))
        duration_ms = int(meta["duration_ms"])
        words = [WordTiming.model_validate(w) for w in meta.get("words", [])]
        source = meta.get("timing_source", "native")
        # Clips cached before the current alignment pass (estimated timings, or aligned
        # before unscripted-tail trimming existed) are re-processed from the cached audio:
        # no new TTS call, and the result is written back so it happens once per clip.
        if provider.word_aligner is not None and (
            source != "aligned" or meta.get("align_version") != ALIGN_VERSION
        ):
            words, source, duration_ms = provider.timed_words(text, cached_mp3, duration_ms)
            shutil.copy2(cached_mp3, output_path)  # the cached clip may have been trimmed
            _write_cache_meta(cached_meta, duration_ms, words, source)
        return SynthesizedBeat(
            audio_path=output_path,
            duration_ms=duration_ms,
            words=words,
            timing_source=source,
        )

    synth = provider.synthesize_beat(
        text=text,
        output_path=output_path,
        channel_audio=channel_audio,
    )
    shutil.copy2(output_path, cached_mp3)
    _write_cache_meta(cached_meta, synth.duration_ms, synth.words, synth.timing_source)
    return synth


def _write_cache_meta(
    path: Path, duration_ms: int, words: list[WordTiming], timing_source: str
) -> None:
    path.write_text(
        json.dumps(
            {
                "duration_ms": duration_ms,
                "timing_source": timing_source,
                "align_version": ALIGN_VERSION if timing_source == "aligned" else None,
                "words": [w.model_dump(mode="json") for w in words],
            },
            indent=2,
        ),
        encoding="utf-8",
    )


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
    held_before_ms: dict[int, int] | None = None,
    pauses_ms: list[int] | None = None,
) -> tuple[list[Beat], int, list[tuple[int, int]]]:
    """Compute exact 30fps frame offsets, word frames, and active speech intervals using tiered pauses.

    `held_before_ms[i]`: silence held before beat i that belongs to no beat (an intro sting); the
    previous beat does not stretch over it. `pauses_ms`: the rest after each beat, in place of
    `beat.pause_after_ms` (0 is allowed there: beats cut from one voiced passage run on directly).
    """
    aligned: list[Beat] = []
    speech_intervals: list[tuple[int, int]] = []
    cursor_ms = 0
    held_before_ms = held_before_ms or {}

    for i, (beat, synth) in enumerate(zip(beats, synth_results)):
        cursor_ms += max(0, int(held_before_ms.get(i, 0)))
        pause_ms = max(0, int(pauses_ms[i])) if pauses_ms is not None else max(120, int(beat.pause_after_ms))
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


def intro_index(beats: list[Beat], intro_after: str) -> int:
    """Index of the beat the intro sting plays before: after the hook beats, after the opening chapter
    (the whole cold open), or at the very start."""
    if intro_after == "start":
        return 0
    if intro_after == "first_chapter":
        first = (beats[0].chapter_label or "").split("—")[0].strip() if beats else ""
        nxt = [i for i, b in enumerate(beats) if (b.chapter_label or "").split("—")[0].strip() != first]
        return nxt[0] if nxt else 0
    hook = [i for i, b in enumerate(beats) if b.act == "hook"]
    return (hook[-1] + 1) if hook and hook[-1] + 1 < len(beats) else 0


def plan_passages(
    beats: list[Beat],
    channel_audio: ChannelAudio,
    max_chars: int,
    breaks: set[int] = frozenset(),
) -> list[list[int]]:
    """Group consecutive beats voiced in one take: same chapter, same voice settings (key beats use
    another model), at most `max_chars` of text. A passage also starts at every index in `breaks`."""
    groups: list[list[int]] = []
    n = len(beats)
    prev_audio = None
    for i, b in enumerate(beats):
        audio = beat_channel_audio(channel_audio, b, i, n).model_dump()
        g = groups[-1] if groups else None
        chars = sum(len(beats[j].narration) + 1 for j in g) if g else 0
        if (
            g is None
            or i in breaks
            or audio != prev_audio
            or (b.chapter_label or "").split("—")[0].strip() != (beats[g[-1]].chapter_label or "").split("—")[0].strip()
            or chars + len(b.narration) > max_chars
        ):
            groups.append([i])
        else:
            g.append(i)
        prev_audio = audio
    return groups


def split_passage(
    group: list[Beat], synth: SynthesizedBeat
) -> list[SynthesizedBeat]:
    """One voiced passage as per-beat timing slices of the same file (nothing is cut out of the audio).

    Each boundary sits halfway through the silence between one beat's last word and the next beat's
    first; the slices tile the passage exactly, so laying them end to end with no pause reproduces it.
    """
    counts = [len(b.narration.split()) for b in group]
    words = synth.words
    if len(words) != sum(counts):  # the voice's word list doesn't follow the script's spacing
        text = " ".join(b.narration.strip() for b in group)
        words = proportional_word_timings(text, synth.duration_ms)
    bounds = [0]
    k = 0
    for c in counts[:-1]:
        k += c
        end_prev, start_next = words[k - 1].end_ms, words[k].start_ms
        bounds.append(max(bounds[-1], end_prev + max(0, start_next - end_prev) // 2))
    bounds.append(max(bounds[-1], synth.duration_ms))
    out: list[SynthesizedBeat] = []
    k = 0
    for j, c in enumerate(counts):
        lo = bounds[j]
        seg_words = [
            w.model_copy(update={"start_ms": w.start_ms - lo, "end_ms": w.end_ms - lo})
            for w in words[k : k + c]
        ]
        k += c
        out.append(
            SynthesizedBeat(
                audio_path=synth.audio_path,
                duration_ms=bounds[j + 1] - lo,
                words=seg_words,
                timing_source=synth.timing_source,
            )
        )
    return out


def _silence(beats_dir: Path, cache: dict[int, Path], ms: int) -> Path:
    if ms not in cache:
        path = beats_dir / f"pause_{ms}ms.mp3"
        _create_silence_mp3(path, ms)
        cache[ms] = path
    return cache[ms]


def build_audio_and_timeline(
    storyboard: Storyboard,
    provider: AudioProvider,
    work_dir: Path,
    strict_cues: bool = False,
) -> tuple[Storyboard, Path, list[str]]:
    """Synthesize every beat with SHA-256 caching, concatenate tiered-pause narration, and align cues.

    The channel's `audio.voice_by: passage` voices consecutive beats as one take (natural intonation
    across sentences; text voices only, never recorded takes). The channel's bookends hold silence
    for an intro sting after the hook and an end card after the last beat (music only).
    """
    # Rests between beats follow the script's structure (engine/audio/pacing.py); they only change the
    # silence between clips, never which clips are voiced.
    storyboard = storyboard.model_copy(update={"beats": plan_pauses(storyboard.beats)})
    beats = storyboard.beats
    audio_cfg = storyboard.channel_profile.audio
    bookends = storyboard.channel_profile.bookends
    fps = storyboard.fps
    work_dir = Path(work_dir)
    beats_dir = work_dir / "beats"
    cache_dir = work_dir / "cache"
    beats_dir.mkdir(parents=True, exist_ok=True)

    intro_ms = int(round(max(0.0, bookends.intro_seconds) * 1000))
    outro_ms = int(round(max(0.0, bookends.outro_seconds) * 1000))
    intro_at = intro_index(beats, bookends.intro_after) if intro_ms and beats else -1

    pause_cache: dict[int, Path] = {}
    synth_results: list[SynthesizedBeat] = []
    pauses: list[int] = []
    full_parts: list[Path] = []

    by_passage = audio_cfg.voice_by == "passage" and getattr(provider, "voices_text", True)
    groups = (
        plan_passages(beats, audio_cfg, audio_cfg.passage_max_chars, breaks={intro_at} if intro_at > 0 else set())
        if by_passage
        else [[i] for i in range(len(beats))]
    )

    provider.prepare(storyboard, work_dir)
    for group in groups:
        first = beats[group[0]]
        if group[0] == intro_at:
            full_parts.append(_silence(beats_dir, pause_cache, intro_ms))
        ca = beat_channel_audio(audio_cfg, first, group[0], len(beats))
        if len(group) == 1:
            provider.bind_beat(first.id, work_dir)
            out_mp3 = beats_dir / f"beat_{group[0] + 1:02d}_{first.id}.mp3"
            text = first.narration
        else:
            out_mp3 = beats_dir / f"passage_{group[0] + 1:02d}-{group[-1] + 1:02d}_{first.id}.mp3"
            text = " ".join(beats[j].narration.strip() for j in group)
        synth = synthesize_beat_cached(
            provider=provider, text=text, output_path=out_mp3, channel_audio=ca, cache_dir=cache_dir
        )
        parts = [synth] if len(group) == 1 else split_passage([beats[j] for j in group], synth)
        synth_results.extend(parts)
        full_parts.append(out_mp3)
        target_pause = max(120, int(beats[group[-1]].pause_after_ms))
        # Account for natural trailing silence already baked into the synthesized MP3 so we don't
        # double-count silence and create metronomic dead-air gaps between passages.
        trailing_ms = (
            max(0, synth.duration_ms - synth.words[-1].end_ms)
            if synth.words
            else 0
        )
        effective_pause = max(0, target_pause - trailing_ms)
        if effective_pause >= 50:
            pauses.extend([0] * (len(group) - 1) + [effective_pause])
            full_parts.append(_silence(beats_dir, pause_cache, effective_pause))
        else:
            pauses.extend([0] * len(group))

    if outro_ms:
        full_parts.append(_silence(beats_dir, pause_cache, outro_ms))
    # Append a clean 800ms settle tail after the final beat for visual settle & music fade-out
    tail_ms = 800
    full_parts.append(_silence(beats_dir, pause_cache, tail_ms))

    full_narration = work_dir / "narration.mp3"
    _concat_mp3s(full_parts, full_narration)

    aligned_beats, total_frames, speech_intervals = align_beats_to_frames(
        beats,
        synth_results,
        fps=fps,
        held_before_ms={intro_at: intro_ms} if intro_at >= 0 else None,
        pauses_ms=pauses,
    )
    updates: dict = {}
    if intro_at >= 0 and aligned_beats:
        nxt = aligned_beats[intro_at]
        intro_frames = int(round(intro_ms / 1000.0 * fps))
        updates.update(intro_start_frame=max(0, nxt.start_frame - intro_frames), intro_frames=intro_frames)
    outro_frames = int(round(outro_ms / 1000.0 * fps))
    actual_full_frames = int(math.ceil((probe_duration_ms(full_narration) / 1000.0) * fps))
    total_frames = max(total_frames + outro_frames + int(round((tail_ms / 1000.0) * fps)), actual_full_frames)
    if aligned_beats:
        last_b = aligned_beats[-1]
        if outro_frames:
            outro_start = last_b.start_frame + last_b.duration_frames
            updates.update(outro_start_frame=outro_start, outro_frames=total_frames - outro_start)
        else:
            extended_dur = max(last_b.duration_frames, total_frames - last_b.start_frame)
            aligned_beats[-1] = last_b.model_copy(update={"duration_frames": extended_dur})

    timed_sb = storyboard.model_copy(
        update={
            "beats": aligned_beats,
            "total_frames": total_frames,
            "speech_intervals": speech_intervals,
            "intro_start_frame": 0,
            "intro_frames": 0,
            "outro_start_frame": 0,
            "outro_frames": 0,
            **updates,
        }
    )
    cued_sb, cue_warnings = align_storyboard_cues(timed_sb, strict=strict_cues)
    return cued_sb, full_narration, cue_warnings
