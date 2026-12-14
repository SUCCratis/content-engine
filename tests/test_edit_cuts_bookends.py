"""Edit cuts on words, passage voicing, intro/outro bookends and the runtime floor (no TTS, no network)."""

from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

import pytest

from engine.audio.base import AudioProvider, SynthesizedBeat, probe_duration_ms, proportional_word_timings
from engine.audio.timeline import build_audio_and_timeline, plan_passages, split_passage
from engine.config import EngineSettings
from engine.models import (
    Beat, ChannelAudio, ChannelBookends, CueSpec, ShotType, Storyboard, ThumbnailSpec, VisualComponentType, WordTiming,
)
from engine.packaging.edit_cuts import MIN_SHOT_FRAMES, apply_edit_cuts, cut_mode
from engine.qa.post_render import check_ending_length, check_runtime_floor, runtime_floor_line
from engine.router import load_channels


def _beat(i, text, chapter="Chapter 1 — A", shot=ShotType.MEDIA_OR_3D_HERO, act="act1", voice=""):
    comp = VisualComponentType.STAT_CALLOUT if shot == ShotType.STAT_CALLOUT else VisualComponentType.MEDIA_OR_3D_HERO
    return Beat(id=f"b{i:02d}", act=act, shot_type=shot, visual_component=comp, chapter_label=chapter,
                headline="h", narration=text, voice=voice)


def _timed(beats, fps=30, words_per_s=3.0, pause_frames=10):
    """Lay beats end to end like the audio stage: words at a steady rate, a pause after each beat."""
    out, f = [], 0
    for b in beats:
        ws, wf = [], f
        for w in b.narration.split():
            n = int(fps / words_per_s)
            ws.append(WordTiming(word=w, start_ms=int(wf * 1000 / fps), end_ms=int((wf + n - 2) * 1000 / fps),
                                 start_frame=wf, end_frame=wf + n - 2))
            wf += n
        dur = (wf - f) + pause_frames
        out.append(b.model_copy(update={"start_frame": f, "duration_frames": dur, "words": ws}))
        f += dur
    return out


LINE = "one two three four five six seven eight nine ten eleven twelve"


def test_cut_modes_follow_script_structure() -> None:
    a, b = _beat(1, LINE), _beat(2, "That carries on.")
    assert cut_mode(a, b) == "late"  # inside a thought: cut on a word of the next line
    assert cut_mode(_beat(1, LINE, shot=ShotType.STAT_CALLOUT), _beat(2, LINE)) == "late"  # the figure holds
    assert cut_mode(a, _beat(2, LINE, chapter="Chapter 2 — B")) == "gap"  # chapter turn: clean
    assert cut_mode(_beat(1, "Does it hang?"), _beat(2, LINE)) == "gap"
    modes = {cut_mode(_beat(i, LINE), _beat(i + 1, LINE)) for i in range(40)}
    assert modes == {"gap", "late", "early"}  # ordinary boundaries mix all three


def test_edit_cuts_move_off_the_pause_and_keep_the_guards() -> None:
    beats = _timed([_beat(i, LINE) for i in range(12)])
    # beat 5 has a cue early in its line: its picture must be up before it fires
    beats[5] = beats[5].model_copy(update={"cues": [CueSpec(id="c", stage=1, trigger_phrase="two",
                                                            resolved_frame=beats[5].start_frame + 12)]})
    cut = apply_edit_cuts(beats)
    assert cut[0].start_frame == beats[0].start_frame
    assert cut[-1].start_frame + cut[-1].duration_frames == beats[-1].start_frame + beats[-1].duration_frames
    for x, y in zip(cut, cut[1:]):
        assert x.start_frame + x.duration_frames == y.start_frame  # contiguous
        assert x.duration_frames >= MIN_SHOT_FRAMES
    moved = [c.start_frame != b.start_frame for b, c in zip(beats[1:], cut[1:])]
    assert sum(moved) >= len(moved) // 2  # most cuts left the silence
    assert cut[5].start_frame <= beats[5].cues[0].resolved_frame - 8
    assert apply_edit_cuts(beats) == cut  # steady: same input, same edit


def test_late_cuts_hold_at_most_a_moment_and_intro_can_follow_the_cold_open() -> None:
    from engine.audio.timeline import intro_index
    from engine.packaging.edit_cuts import LATE_MAX_FRAMES

    beats = _timed([_beat(i, LINE, shot=ShotType.STAT_CALLOUT) for i in range(6)], words_per_s=1.0)
    for b, c in zip(beats[1:], apply_edit_cuts(beats)[1:]):
        assert c.start_frame - b.words[0].start_frame <= LATE_MAX_FRAMES
    opening = [_beat(0, "a", act="hook"), _beat(1, "b"), _beat(2, "c"), _beat(3, "d", chapter="Chapter 2 — B")]
    assert intro_index(opening, "hook") == 1
    assert intro_index(opening, "first_chapter") == 3
    assert intro_index(opening, "start") == 0


def test_edit_cuts_leave_the_intro_boundary_alone() -> None:
    beats = _timed([_beat(i, LINE) for i in range(4)])
    intro_start = beats[2].start_frame - 5
    cut = apply_edit_cuts(beats, intro_start_frame=intro_start)
    assert cut[2].start_frame == beats[2].start_frame


def test_passages_group_a_chapter_and_split_back_into_beats() -> None:
    audio = ChannelAudio(elevenlabs_model="base", elevenlabs_key_model="key")
    beats = [
        _beat(0, "Hook line.", act="hook"), _beat(1, "Second hook line.", act="hook"),
        _beat(2, "A line."), _beat(3, "Another line."), _beat(4, "Key line.", voice="key"), _beat(5, "After key."),
        _beat(6, "New chapter.", chapter="Chapter 2 — B"), _beat(7, "x" * 590, chapter="Chapter 2 — B"),
    ]
    groups = plan_passages(beats, audio, max_chars=600, breaks={3})
    assert groups == [[0, 1], [2], [3], [4], [5], [6], [7]]
    assert plan_passages(beats, audio, max_chars=600) [1] == [2, 3]

    group = [_beat(1, "one two three."), _beat(2, "four five."), _beat(3, "six.")]
    text = " ".join(b.narration for b in group)
    synth = SynthesizedBeat(audio_path=Path("p.mp3"), duration_ms=3000, words=proportional_word_timings(text, 3000))
    parts = split_passage(group, synth)
    assert sum(p.duration_ms for p in parts) == 3000  # tiles the take exactly
    assert [len(p.words) for p in parts] == [3, 2, 1]
    assert all(p.words[0].start_ms >= 0 and p.words[-1].end_ms <= p.duration_ms for p in parts)


class _SilentVoice(AudioProvider):
    """Writes silence of a length set by the text, with proportional word timings."""

    name = "edge_tts"

    def __init__(self) -> None:
        self.calls: list[str] = []

    def synthesize_beat(self, text, output_path, channel_audio):
        self.calls.append(text)
        ms = 300 * len(text.split())
        subprocess.run(["ffmpeg", "-y", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo", "-t", f"{ms / 1000:.3f}",
                        "-c:a", "libmp3lame", str(output_path)], capture_output=True, check=True)
        d = probe_duration_ms(output_path)
        return SynthesizedBeat(audio_path=output_path, duration_ms=d, words=proportional_word_timings(text, d))


def _storyboard(beats, bookends: ChannelBookends, voice_by="beat") -> Storyboard:
    settings = EngineSettings.load()
    macro = {c.slug: c for c in load_channels(settings.channels_dir)}["macro_signal"]
    profile = macro.model_copy(update={"bookends": bookends,
                                       "audio": macro.audio.model_copy(update={"voice_by": voice_by})})
    return Storyboard(run_id="t", title="T", topic="T", channel_profile=profile,
                      thumbnail_spec=ThumbnailSpec(headline="T", stat_badge="", subtext=""), beats=beats)


@pytest.mark.skipif(shutil.which("ffmpeg") is None, reason="needs ffmpeg")
@pytest.mark.parametrize("voice_by", ["beat", "passage"])
def test_bookends_hold_silence_after_the_hook_and_at_the_end(tmp_path: Path, voice_by: str) -> None:
    beats = [_beat(0, "Hook one two.", act="hook"), _beat(1, "Hook three four.", act="hook"),
             _beat(2, "Chapter line one."), _beat(3, "Chapter line two."), _beat(4, "The last line.")]
    voice = _SilentVoice()
    sb, mp3, _ = build_audio_and_timeline(
        _storyboard(beats, ChannelBookends(intro_seconds=2.0, outro_seconds=10.0), voice_by), voice, tmp_path)
    assert sb.intro_frames == 60 and sb.outro_frames >= 300
    assert sb.beats[1].start_frame + sb.beats[1].duration_frames <= sb.intro_start_frame + 1  # hook doesn't stretch
    assert sb.beats[2].start_frame >= sb.intro_start_frame + sb.intro_frames - 1  # chapter 1 starts after the sting
    assert sb.beats[-1].start_frame + sb.beats[-1].duration_frames == sb.outro_start_frame
    assert abs(probe_duration_ms(mp3) / 1000 * 30 - sb.total_frames) <= 3  # the track matches the timeline
    if voice_by == "passage":
        assert len(voice.calls) < len(beats)  # whole lines voiced together
        assert "Chapter line one. Chapter line two." in " ".join(voice.calls)
    else:
        assert len(voice.calls) == len(beats)
    # the end card never counts as the ending: a 300 s card would otherwise trip the long-ending warning
    long_card = sb.model_copy(update={"total_frames": sb.outro_start_frame + 9000, "outro_frames": 9000})
    assert check_ending_length(long_card) == []


def test_runtime_floor_is_reported_and_checked() -> None:
    beats = [_beat(0, LINE)]
    sb = _storyboard(beats, ChannelBookends(min_runtime_seconds=485)).model_copy(update={"total_frames": 30 * 470})
    assert [f.check for f in check_runtime_floor(sb)] == ["runtime_floor"]
    assert "-15s" in runtime_floor_line(sb)
    ok = sb.model_copy(update={"total_frames": 30 * 501})
    assert check_runtime_floor(ok) == [] and "+16s" in runtime_floor_line(ok)


def test_visual_hold_keeps_the_previous_picture_up() -> None:
    from engine.packaging.edit_cuts import apply_holds
    from engine.qa.post_render import check_component_runs, check_duplicate_visuals
    import numpy as np

    beats = _timed([_beat(i, LINE) for i in range(5)])
    beats[2] = beats[2].model_copy(update={"visual": "hold"})
    beats[3] = beats[3].model_copy(update={"visual": "hold"})
    held = apply_holds(beats)
    assert held[1].start_frame + held[1].duration_frames == beats[3].start_frame + beats[3].duration_frames
    assert held[2].data_payload.get("held") and held[3].data_payload.get("held")
    assert not held[1].data_payload.get("held") and held[4] == beats[4]
    # QA: a held line shows the picture before it, which is not a duplicate visual
    sb = _storyboard(held, ChannelBookends())
    same = {b.id: np.zeros(256, dtype=bool) for b in held}
    flagged = {f.beat_id for f in check_duplicate_visuals(sb, same)}
    assert not flagged & {"b02", "b03"}
    assert check_component_runs(sb) == [] or all(f.beat_id not in {"b02", "b03"} for f in check_component_runs(sb))


def test_visual_line_round_trips_through_script_md(tmp_path: Path) -> None:
    from engine.models import FactGraph
    from engine.narrative.script_io import parse_script_md_strict, write_script_md
    from engine.studio.script_source import parse_script_beats

    beats = [Beat(id=f"b0{i}", act="act2", shot_type=ShotType.EDITORIAL_CLIPPING, narration=f"Line {i} here.",
                  visual_component=VisualComponentType.EDITORIAL_ARTIFACT, headline=f"b0{i}", visual=v)
             for i, v in ((1, ""), (2, "hold"), (3, "cut on Line 3"))]
    sb = _storyboard(beats, ChannelBookends())
    path = write_script_md(sb, tmp_path / "03_script.md")
    text = path.read_text(encoding="utf-8")
    assert "Visual: hold" in text
    assert "Visual: cut on Line 3" in text
    parsed, _ = parse_script_md_strict(path, FactGraph(topic="T", hook_thesis="T", facts=[]), sb.channel_profile, "t", existing=sb)
    assert [b.visual for b in parsed.beats] == ["", "hold", "cut on Line 3"]
    assert all("Visual" not in b.narration for b in parsed.beats)
    assert all("Visual" not in b.narration for b in parse_script_beats(text))  # teleprompter never reads it


def test_visual_cut_on_phrase_delays_cut_and_stretches_previous_beat() -> None:
    from engine.models import CueSpec
    from engine.packaging.edit_cuts import apply_edit_cuts, apply_holds

    line_b = "First sentence sets up context before AAA study numbers land cleanly at the end."
    beats = _timed([_beat(0, LINE), _beat(1, line_b)])
    end_cue = CueSpec(id="b01_c1", stage=1, trigger_phrase="end", action="reveal", resolved_frame=beats[1].words[-1].start_frame)
    beats[1] = beats[1].model_copy(update={"visual": "cut on AAA study", "cues": [end_cue]})
    cut = apply_holds(apply_edit_cuts(beats))
    aaa_word = next(w for w in beats[1].words if w.word == "AAA")
    assert cut[1].start_frame == aaa_word.start_frame - 2
    assert cut[0].start_frame + cut[0].duration_frames == cut[1].start_frame
    assert not cut[1].data_payload.get("held")


def test_held_beat_sfx_suppressed_and_recap_chips_attached(tmp_path: Path) -> None:
    from engine.audio.sfx_gen import ensure_sfx_library
    from engine.models import CueSpec, SfxCue
    from engine.packaging.render_bridge import attach_recap_chips, strip_held_sfx

    b0 = Beat(
        id="b01",
        act="act1",
        shot_type=ShotType.STAT_CALLOUT,
        narration="Costs rose 54 percent.",
        visual_component=VisualComponentType.STAT_CALLOUT,
        headline="Repair Costs Surged Since 2019",
        data_payload={"hero_stat": "+54.0%", "date_span": "2019–2026"},
    )
    b1 = Beat(
        id="b02",
        act="act2",
        shot_type=ShotType.MEDIA_OR_3D_HERO,
        narration="Both forces hit together.",
        visual_component=VisualComponentType.MEDIA_OR_3D_HERO,
        headline="Two Forces",
        data_payload={"recap_beats": ["b01"]},
    )
    b2 = Beat(
        id="b03",
        act="act2",
        shot_type=ShotType.EDITORIAL_CLIPPING,
        narration="Held line.",
        visual_component=VisualComponentType.EDITORIAL_CLIPPING,
        headline="Held",
        data_payload={"held": True},
        cues=[CueSpec(id="b03_c1", stage=1, trigger_phrase="Held line", action="highlight", sfx_cue=SfxCue.WHOOSH)],
    )
    with_chips = attach_recap_chips([b0, b1, b2])
    assert with_chips[1].data_payload["recap_chips"] == [
        {"label": "Repair Costs Surged Since 2019", "stat": "+54.0%", "tone": "warning"}
    ]
    cleaned = strip_held_sfx(with_chips)
    assert cleaned[2].cues[0].sfx_cue is None

    sfx_dir = ensure_sfx_library(tmp_path / "sfx")
    assert (sfx_dir / "intro_sting.wav").exists()
    assert (sfx_dir / "outro_chime.wav").exists()
