"""Edit cuts: where each beat's picture changes, relative to the voice.

The audio stage lays beats end to end, so every visual cut lands in the pause between two clips.
Cut after cut on the silence is the metronome a viewer hears as "automated". An editor cuts on words
instead, and varies it:

- "gap"   : in the silence (chapter turns, after a question): a clean break;
- "late"  : on the 2nd-4th word of the next line (an L-cut): the old picture holds while the new
            line starts. Used after a number lands, so the figure sits a moment, and inside a thought;
- "early" : on the last word of the current line (a J-cut): the new picture arrives as the line ends.

Ordinary boundaries mix the three from a steady hash of the beat id (never random), so a re-render
gives the same edit. Only the visual Sequences move: the narration is one continuous track.

Guards: no shot gets shorter than MIN_SHOT_FRAMES, a beat's own cues stay on its own picture (a cut
never lands after a cue of the beat before it, or after the first cue of the beat it introduces), and
the boundary next to an intro sting is left alone.
"""

from __future__ import annotations

import hashlib
import re

from engine.audio.pacing import CONTINUATION_OPENERS, chapter_of, first_word, lands_a_number
from engine.models import Beat

MIN_SHOT_FRAMES = 36  # 1.2 s at 30 fps
CUE_CLEARANCE_BEFORE = 12  # frames a beat's last cue keeps on screen before its picture leaves
CUE_CLEARANCE_AFTER = 8  # frames a new picture is up before its first cue fires
LATE_MAX_FRAMES = 24  # an L-cut holds the old picture at most this far into the next line
_CUT_ON_PREFIX = "cut on "


def _norm_tok(s: str) -> str:
    return re.sub(r"^[^a-z0-9]+|[^a-z0-9]+$", "", s.lower())


def _phrase_cut_frame(beat: Beat, visual: str) -> int | None:
    """Resolve `Visual: cut on <phrase>` to the first matching contiguous phrase in `beat.words`."""
    v = (visual or "").strip()
    if not v.lower().startswith(_CUT_ON_PREFIX) or not beat.words:
        return None
    needles = [_norm_tok(t) for t in v[len(_CUT_ON_PREFIX):].split()]
    needles = [t for t in needles if t]
    if not needles:
        return None
    wtoks = [_norm_tok(w.word) for w in beat.words]
    n = len(needles)
    for j in range(len(wtoks) - n + 1):
        if wtoks[j : j + n] == needles:
            return max(0, beat.words[j].start_frame - 2)
    return None


def _h(beat_id: str) -> int:
    return int(hashlib.sha1(f"cut|{beat_id}".encode("utf-8")).hexdigest()[:6], 16)


def cut_mode(a: Beat, b: Beat) -> str:
    """How the cut from `a` to `b` sits against the voice: gap | late | early."""
    if chapter_of(a) != chapter_of(b):
        return "gap"
    if lands_a_number(a):
        return "late"
    if a.narration.rstrip().endswith("?"):
        return "gap"
    if first_word(b.narration) in CONTINUATION_OPENERS:
        return "late"
    r = _h(a.id) % 10
    return "early" if r < 4 else ("late" if r < 8 else "gap")


def _cue_frames(beat: Beat) -> list[int]:
    return [c.resolved_frame for c in beat.cues if isinstance(c.resolved_frame, int)]


def _target(a: Beat, b: Beat, mode: str) -> int:
    end_a = a.words[-1].end_frame if a.words else b.start_frame
    start_b = b.words[0].start_frame if b.words else b.start_frame
    if mode == "late" and len(b.words) >= 3:
        k = 1 + _h(b.id) % 3  # 2nd..4th word
        k = min(k, len(b.words) - 1)
        while k > 1 and b.words[k].start_frame - start_b > LATE_MAX_FRAMES:
            k -= 1  # a held picture lingers at most ~0.8 s into the next line
        return min(b.words[k].start_frame, start_b + LATE_MAX_FRAMES)
    if mode == "early" and a.words:
        w = a.words[-1]
        if len(a.words) >= 2 and (w.end_frame - w.start_frame) < 8:
            w = a.words[-2]  # a clipped last word is too short to cut on; take the one before
        return w.start_frame
    # gap: a little past the middle of the silence, so the picture changes just before the voice
    return end_a + max(0, int(round((start_b - end_a) * 0.6)))


def apply_edit_cuts(beats: list[Beat], intro_start_frame: int = -1) -> list[Beat]:
    """Move each beat's start to an edit cut (see module docstring). Beats stay contiguous; the last
    beat keeps its end, the first its start. Beats without word timings keep their cut."""
    if len(beats) < 2:
        return beats
    starts = [b.start_frame for b in beats]
    end_last = beats[-1].start_frame + beats[-1].duration_frames
    for i in range(len(beats) - 1):
        a, b = beats[i], beats[i + 1]
        if 0 <= intro_start_frame and a.start_frame < intro_start_frame <= b.start_frame:
            continue  # the intro sting sits here; its edges are fixed
        b_end = b.start_frame + b.duration_frames if i + 2 < len(beats) else end_last
        a_cues, b_cues = _cue_frames(a), _cue_frames(b)
        lo = max(starts[i] + MIN_SHOT_FRAMES, (max(a_cues) + CUE_CLEARANCE_BEFORE) if a_cues else 0)
        hi = min(b_end - MIN_SHOT_FRAMES, (min(b_cues) - CUE_CLEARANCE_AFTER) if b_cues else b_end)
        if lo > hi or not (a.words and b.words):
            continue
        phrase_frame = _phrase_cut_frame(b, b.visual)
        target = phrase_frame if phrase_frame is not None else _target(a, b, cut_mode(a, b))
        starts[i + 1] = min(hi, max(lo, target))
    out: list[Beat] = []
    for i, b in enumerate(beats):
        end = starts[i + 1] if i + 1 < len(beats) else end_last
        out.append(b.model_copy(update={"start_frame": starts[i], "duration_frames": max(1, end - starts[i])}))
    return out


def apply_holds(beats: list[Beat]) -> list[Beat]:
    """Beats marked `Visual: hold` get no picture of their own: the previous picture stays up through
    their line (fewer cards and fewer cuts). The held beat keeps its timing for cues and QA but is
    flagged `data_payload.held`, so the renderer skips it; the beat before it is stretched over it."""
    out = list(beats)
    for i in range(1, len(out)):
        if (out[i].visual or "").strip().lower() != "hold":
            continue
        j = i - 1
        while j > 0 and out[j].data_payload.get("held"):
            j -= 1  # several holds in a row stretch the same picture
        end = out[i].start_frame + out[i].duration_frames
        out[j] = out[j].model_copy(update={"duration_frames": end - out[j].start_frame})
        out[i] = out[i].model_copy(update={"data_payload": {**out[i].data_payload, "held": True}})
    return out
