"""Direct still illustrations after picture cuts. Times below are local to the visible shot."""

from __future__ import annotations

import re
import subprocess
from pathlib import Path

import numpy as np

from engine.models import Beat, VisualComponentType


def _clear_gutter(path: Path) -> bool:
    """Withhold half of a print only if there is paper between two inked subjects."""
    try:
        raw = subprocess.run(
            ["ffmpeg", "-v", "error", "-i", str(path), "-frames:v", "1", "-vf",
             "scale=320:180:force_original_aspect_ratio=decrease:flags=area,"
             "pad=320:180:(ow-iw)/2:(oh-ih)/2:white,format=gray", "-f", "rawvideo", "-"],
            capture_output=True, check=True, timeout=5,
        ).stdout
        image = np.frombuffer(raw, np.uint8).reshape(180, 320)
    except (OSError, ValueError, subprocess.SubprocessError):
        return False
    ink = image < np.percentile(image, 90) - 55
    return bool(ink[:, 144:176].mean() < .04 and
                min(ink[:, 48:144].mean(), ink[:, 176:272].mean()) > .08)


def _tokens(text: str) -> list[str]:
    return re.findall(r"[\w’'-]+", text.casefold())


def _phrase_span(beat: Beat, phrase: str, near: int, fps: int) -> tuple[int, int] | None:
    """Use a whole phrase, preferring the occurrence nearest the cue (including J/L cuts)."""
    target = _tokens(phrase)
    words = [(token, w.start_frame) for w in beat.words for token in _tokens(w.word)]
    tokens = [token for token, _ in words]
    matches = [(frame, words[i + len(target) - 1][1]) for i, (_, frame) in enumerate(words)
               if target and tokens[i:i + len(target)] == target]
    if not matches:
        return None
    first, last = min(matches, key=lambda span: abs(span[0] - near))
    return first - round(0.13 * fps), last


def _echo(title: str, phrase: str) -> bool:
    """Keep new information even when an action shares a noun with the headline."""
    head = set(_tokens(title))
    words = set(_tokens(phrase))
    # Never discard a negation, a new quantity, or a second verb as "overlap".
    return bool(words) and words - head <= {"the", "a", "an", "back", "in", "of", "its"}


def _direction(beat: Beat, holds: list[Beat], previous: str, fps: int) -> dict:
    start = beat.start_frame

    # Keep late reveals readable even if the picture leaves before the spoken phrase ends.
    def local(frame: int) -> int:
        return max(0, min(frame - start, beat.duration_frames - round(0.65 * fps)))

    accents = []
    for line in [beat, *holds]:
        if line is not beat and line.headline and ":" not in line.headline:
            # A held thought continues the same drawing. Let its own headline
            # carry the change in subject until its more specific cue arrives.
            onset = line.words[0].start_frame if line.words else line.start_frame
            if line.cues and (line.cues[0].resolved_frame or onset) - onset > 2 * fps:
                accents.append({"text": line.headline, "at": local(onset), "beat": line.id,
                                "finish": local(onset + fps)})
        for cue in line.cues:
            phrase = cue.trigger_phrase.strip()
            if not phrase:
                continue
            near = cue.resolved_frame if cue.resolved_frame is not None else line.start_frame
            span = _phrase_span(line, phrase, near, fps)
            # Never typeset unspoken cue directions or introduce numbers from a cue.
            if phrase.casefold() not in line.narration.casefold():
                continue
            fallback = near if cue.resolved_frame is not None else line.start_frame + line.duration_frames // 3
            at, last = span or (fallback, fallback)
            if line is not beat and accents and accents[-1]["beat"] == line.id and not phrase.endswith((".", "!", "?")):
                # Emphasize the held headline on the trigger instead of swapping it for a fragment.
                accents[-1]["emphasis"] = local(at)
            else:
                accents.append({"text": phrase, "at": local(at), "beat": line.id, "finish": local(last)})
    accents.sort(key=lambda a: a["at"])
    first = next((a for a in accents if a["beat"] == beat.id), None)
    cue = first["text"] if first else ""
    hit = first["at"] if first else local(start + beat.duration_frames // 3)
    plan = {"accents": accents, "hit": hit}
    # Let the first clause bring the drawing into focus before the main reveal.
    plan["focus"] = next((local(w.start_frame) for w in beat.words
                          if fps // 2 < w.start_frame - start < hit and w.word.endswith((",", ".", ":"))),
                         hit // 2)

    # Start with the relationship the author supplied. Only use paired layouts when
    # the two parts have distinct spoken anchors. Never split a range or invent a label.
    choices = []
    chips = beat.data_payload.get("recap_chips") or []
    if chips:
        choices.append("recap")
        join = _phrase_span(beat, "and", start, fps)
        plan["second"] = local(join[1] if join else start + fps)
    bridge = re.fullmatch(r"From (.+?) to (.+)", beat.headline, re.I)
    pair = re.fullmatch(r"(.+?) (and|into) (.+)", cue, re.I)
    if not chips and bridge:
        left, right = bridge.groups()
        span = _phrase_span(beat, right, start + hit, fps)
        if not span:
            span = _phrase_span(beat, right.split()[-1], start + hit, fps)
        if span and local(span[0]) >= fps // 2:
            choices.append("bridge")
            plan.update(left=left, right=right, second=local(span[0]))
    elif not chips and pair and len(accents) == 1 and not re.search(r"\d", cue):
        left, link, right = pair.groups()
        span = _phrase_span(beat, right, start + hit, fps)
        # A leading participle can describe the whole picture, not the left subject.
        if (span and local(span[0]) - hit >= fps // 2 and max(len(left), len(right)) <= 30
                and not re.match(r"\w+ing\b", left, re.I)):
            choices.append("pair")
            plan.update(left=left, right=right, link=link.lower(), second=local(span[0]))
    # A long thought benefits from a column beside the engraving. Short titles
    # can span a plate. Vary actual geometry, never a beat-ID hash or colour.
    choices += ["spread", "plate"] if len(beat.headline) > 30 or holds else ["plate", "spread"]
    plan["layout"] = next(layout for layout in choices if layout != previous)
    if first and plan["layout"] not in {"pair", "bridge"}:
        if _echo(beat.headline, cue):
            first["echo"] = True
        elif (_echo(cue, beat.headline) and len(_tokens(beat.headline)) >= 4
              and not re.search(r"\d|\b(no|not|never|without)\b|n['’]t", cue, re.I)):
            first["echo"] = True
    return plan


def direct_stills(beats: list[Beat], fps: int, public_dir: Path | None = None) -> list[Beat]:
    """Preserve the shot through holds, including their words without moving audio or cues."""
    out = list(beats)
    previous = ""
    for i, beat in enumerate(beats):
        p = beat.data_payload
        if p.get("held"):
            continue
        if (beat.visual_component != VisualComponentType.MEDIA_OR_3D_HERO
                or not p.get("asset_file") or p.get("asset_kind") != "image"):
            previous = ""
            continue
        # Preserve the existing multi-chip overlay for non-pairs. A second
        # consecutive comparison also needs a different arrangement.
        if p.get("recap_chips") and (len(p["recap_chips"]) != 2 or previous == "recap"):
            previous = "lower third"
            continue
        j = i + 1
        while j < len(beats) and beats[j].data_payload.get("held"):
            j += 1
        plan = _direction(beat, beats[i + 1:j], previous, fps)
        if plan["layout"] == "bridge":
            plan["split"] = bool(public_dir and _clear_gutter(public_dir / p["asset_file"]))
        previous = plan["layout"]
        out[i] = beat.model_copy(update={"data_payload": {**p, "hero_direction": plan}})
    return out
