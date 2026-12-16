"""Direct still illustrations after picture cuts. Times below are local to the visible shot."""

from __future__ import annotations

import re
import subprocess
from pathlib import Path

import numpy as np

from engine.models import Beat, ShotType, VisualComponentType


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


def _detail(path: Path) -> dict | None:
    """Find a saturated ink detail and a free margin for a magnified view of it."""
    try:
        raw = subprocess.run(
            ["ffmpeg", "-v", "error", "-i", str(path), "-frames:v", "1", "-vf",
             "scale=320:180:force_original_aspect_ratio=decrease:flags=area,"
             "pad=320:180:(ow-iw)/2:(oh-ih)/2:white,format=rgb24", "-f", "rawvideo", "-"],
            capture_output=True, check=True, timeout=5,
        ).stdout
        rgb = np.frombuffer(raw, np.uint8).reshape(180, 320, 3)
    except (OSError, ValueError, subprocess.SubprocessError):
        return None
    luminance = rgb.mean(axis=2)
    marks = luminance < 175
    chroma = np.ptp(rgb, axis=2)
    # Prefer the center of a margin. Reject positions that would cover ink.
    yy, xx = np.ogrid[:180, :320]
    candidates = []
    for side in (42, 278):
        for cy in (90, 51, 129):
            if marks[(xx-side)**2 + (yy-cy)**2 < 36**2].mean() > .005:
                continue
            for y in range(24, 160, 6):
                for x in range(30, 294, 6):
                    distance = np.hypot(x-side, y-cy)
                    if not 60 < distance < 165:
                        continue
                    patch = np.s_[y-14:y+14, x-14:x+14]
                    density = marks[patch].mean()
                    if .12 < density < .72:
                        # A continuous colour score keeps subtle accents. Local
                        # contrast rewards detail over paper or a flat strip of trim.
                        score = (chroma[patch].mean()/60 + luminance[patch].std()/170
                                 - abs(.45-density)*.15 - distance*.0003 - abs(y-70)*.003)
                        core = np.s_[y-4:y+4, x-4:x+4]
                        # A pale center often puts the marker on paper between
                        # objects. For these prints prefer a crisp interior feature.
                        sharp = (score + luminance[patch].std()/70
                                 + chroma[y-6:y+6, x-6:x+6].mean()/95 - y*.004)
                        candidates.append((score, sharp, luminance[core].mean(), side, cy, x, y))
    if not candidates:
        return None
    selected = max(candidates)
    if selected[2] > 145:
        selected = max(candidates, key=lambda candidate: candidate[1])
    _, _, _, side, cy, x, y = selected
    # Keep a bright edge from filling half the lens with background. Move
    # toward the interior only when there is ink beyond the selected patch.
    above = marks[y-14:y-6, x-14:x+14].mean()
    below = marks[y+6:y+14, x-14:x+14].mean()
    if below < .3 and above > .7 and y >= 30:
        y -= 14
    elif above < .1 and below > .7:
        y += 5
    return dict(cx=side*6, cy=cy*6, x=x*6, y=y*6)


def _direction(beat: Beat, holds: list[Beat], avoid: set[str], fps: int, path: Path | None) -> dict:
    start = beat.start_frame

    def local(frame: int) -> int:
        return max(0, min(frame - start, beat.duration_frames - round(.65 * fps)))

    # Cues are timing markers only. Never typeset a held line or a trigger phrase as a subtitle.
    accents = []
    for line in [beat, *holds]:
        for cue in line.cues:
            phrase = cue.trigger_phrase.strip()
            if not phrase or phrase.casefold() not in line.narration.casefold():
                continue
            near = cue.resolved_frame if cue.resolved_frame is not None else line.start_frame
            span = _phrase_span(line, phrase, near, fps)
            fallback = near if cue.resolved_frame is not None else line.start_frame + line.duration_frames // 3
            at, last = span or (fallback, fallback)
            accents.append({"text": phrase, "at": local(at), "beat": line.id, "finish": local(last)})
    accents.sort(key=lambda a: a["at"])
    first = next((a for a in accents if a["beat"] == beat.id), None)
    cue = first["text"] if first else ""
    hit = first["at"] if first else local(start + beat.duration_frames // 3)
    focus = next((local(w.start_frame) for w in beat.words
                  if fps // 2 < w.start_frame - start < hit and w.word.endswith((",", ".", ":"))), hit // 2)
    plan = {"accents": accents, "hit": hit, "focus": focus}

    if beat.data_payload.get("recap_chips"):
        join = _phrase_span(beat, "and", start, fps)
        return dict(plan, layout="figures", second=local(join[1] if join else start + fps))

    bridge = re.fullmatch(r"From (.+?) to (.+)", beat.headline, re.I)
    if bridge and "crossing" not in avoid:
        left, right = bridge.groups()
        span = (_phrase_span(beat, right, start + hit, fps)
                or _phrase_span(beat, right.split()[-1], start + hit, fps))
        if span and local(span[0]) >= fps // 2 and max(len(left), len(right)) <= 28:
            return dict(plan, layout="crossing", left=left, right=right, second=local(span[0]),
                        split=bool(path and _clear_gutter(path)))

    pair = re.fullmatch(r"(.+?) (and|into) (.+)", cue, re.I)
    contrast = re.fullmatch(r"([^,]+), ([^,]+)", beat.headline)
    if "duet" not in avoid:
        if contrast and max(map(len, contrast.groups())) <= 25:
            left, right = contrast.groups()
            return dict(plan, layout="duet", left=left, right=right, link="contrast",
                        second=hit, hit=min(focus, hit // 2))
        if pair and len(accents) == 1 and not re.search(r"\d", cue):
            left, link, right = pair.groups()
            span = _phrase_span(beat, right, start + hit, fps)
            if (span and local(span[0]) - hit >= fps // 2 and max(len(left), len(right)) <= 30
                    and not re.match(r"\w+ing\b", left, re.I)):
                return dict(plan, layout="duet", left=left, right=right,
                            link=link.lower(), second=local(span[0]))

    # Successive clauses, time spans and transfers unfold across the original print.
    words = [w for w in beat.words if w.start_frame >= start]
    turns = [local(b.start_frame) for a, b in zip(words, words[1:]) if a.word.endswith(",")]
    progression = len(turns) >= 2 or re.search(
        r"\b(from .+? to |through|instead of|exchange|both|every year|reach\w*)\b",
        beat.narration, re.I)
    if progression and "sequence" not in avoid:
        return dict(plan, layout="sequence", turns=turns[:2] if len(turns) >= 2 else [])
    # A change in the argument invites a close inspection, provided there is room.
    pivot = re.search(r"[.!?]\s|\b(once|even if|forced|driver|because|across)\b", beat.narration, re.I)
    if path and "detail" not in avoid and (pivot or len(_tokens(beat.headline)) <= 2 or "print" in avoid):
        detail = _detail(path)
        if detail:
            return dict(plan, layout="detail", lens=detail)
    if "print" in avoid:
        return dict(plan, layout="sequence", turns=[])
    return dict(plan, layout="print")


def direct_stills(beats: list[Beat], fps: int, public_dir: Path | None = None) -> list[Beat]:
    """Plan active illustrations only. Preserve every clipping, cue and audio interval."""
    out = list(beats)
    previous = ""
    recent: list[tuple[int, str]] = []
    for i, beat in enumerate(beats):
        p = beat.data_payload
        if p.get("held"):
            continue
        if (beat.shot_type != ShotType.MEDIA_OR_3D_HERO
                or beat.visual_component != VisualComponentType.MEDIA_OR_3D_HERO
                or not p.get("asset_file") or p.get("asset_kind") != "image"):
            previous = ""
            continue
        if p.get("recap_chips") and (len(p["recap_chips"]) != 2 or previous == "figures"):
            previous = "lower third"
            continue
        j = i + 1
        while j < len(beats) and beats[j].data_payload.get("held"):
            j += 1
        recent = [(t, name) for t, name in recent if beat.start_frame - t < 60 * fps]
        names = [name for _, name in recent]
        avoid = {previous} | {name for name in names if names.count(name) >= 2}
        path = public_dir / p["asset_file"] if public_dir else None
        plan = _direction(beat, beats[i + 1:j], avoid, fps, path)
        previous = plan["layout"]
        recent.append((beat.start_frame, previous))
        out[i] = beat.model_copy(update={"data_payload": {**p, "hero_direction": plan}})
    return out
