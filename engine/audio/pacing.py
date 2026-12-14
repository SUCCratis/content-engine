"""Pause planning: how long the narration rests after each beat.

A constant gap between every beat is what makes synthetic narration sound flat. The gap after a
beat follows the structure of the script instead (topic-agnostic; nothing here knows what a script is about):

- a chapter turn rests longest, so the new section starts clean;
- a beat that lands a number (stat card, key-voiced beat, the hook) rests next, so the figure sinks in;
- a beat that ends on a question lets it hang a little;
- a beat whose next line continues the same thought ("First," "That complexity", "Because ...") barely rests;
- everything else gets an ordinary gap; ordinary, number and question gaps carry a small steady wobble
  (a function of the beat id, not random), so no two gaps in a row are alike.

Only the silence between clips changes. The clips themselves are cached by their text, so re-planning
pauses never re-voices anything.
"""

from __future__ import annotations

import hashlib
import re

from engine.models import Beat, ShotType

CHAPTER_TURN_MS = 480
AFTER_NUMBER_MS = 320
AFTER_QUESTION_MS = 340
INSIDE_THOUGHT_MS = 140
ORDINARY_MS = 230
ORDINARY_WOBBLE_MS = 40  # +/- around the base gap, rounded to 10 ms

# First words of a beat that carry on the previous beat's sentence or list.
CONTINUATION_OPENERS = frozenset(
    {
        "and", "but", "so", "because", "then", "that", "those", "these", "this", "which", "while",
        "backed", "unlike", "both", "here's", "first", "second", "third", "once", "as", "plus",
    }
)


def chapter_of(beat: Beat) -> str:
    return (beat.chapter_label or "").split("—")[0].strip()


def first_word(text: str) -> str:
    m = re.match(r"[A-Za-z']+", (text or "").strip())
    return m.group(0).lower() if m else ""


def _wobble(beat_id: str) -> int:
    """A steady (per beat id, never random) offset in [-ORDINARY_WOBBLE_MS, +ORDINARY_WOBBLE_MS]."""
    h = int(hashlib.sha1(beat_id.encode("utf-8")).hexdigest()[:6], 16) / 0xFFFFFF  # 0..1
    return int(round((h * 2 - 1) * ORDINARY_WOBBLE_MS / 10.0)) * 10


def lands_a_number(beat: Beat) -> bool:
    return (
        beat.shot_type == ShotType.STAT_CALLOUT
        or (beat.voice or "").strip().lower() == "key"
        or beat.act == "hook"
    )


def pause_after_ms(beat: Beat, nxt: Beat | None) -> int:
    """Rest after `beat`, given the beat that follows it (None for the last beat)."""
    if nxt is None:
        return max(120, int(beat.pause_after_ms))
    if chapter_of(nxt) != chapter_of(beat):
        return CHAPTER_TURN_MS
    if lands_a_number(beat):
        return AFTER_NUMBER_MS + _wobble(beat.id)
    if beat.narration.rstrip().endswith("?"):
        return AFTER_QUESTION_MS + _wobble(beat.id)
    if first_word(nxt.narration) in CONTINUATION_OPENERS:
        return INSIDE_THOUGHT_MS
    return ORDINARY_MS + _wobble(beat.id)


def plan_pauses(beats: list[Beat]) -> list[Beat]:
    """The beats with `pause_after_ms` set from the script's structure (see module docstring)."""
    return [
        b.model_copy(update={"pause_after_ms": pause_after_ms(b, nxt)})
        for b, nxt in zip(beats, beats[1:] + [None])
    ]
