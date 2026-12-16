"""Offline checks for staged stills. All evidence times refer to the picture timeline."""
from collections import defaultdict, deque
from difflib import SequenceMatcher
import json
from pathlib import Path
import re

import numpy as np

from engine.models import Storyboard, VisualComponentType

# 1920x1080 art slots in StillHero.tsx. A parity test guards changes to the renderer.
SLOTS = {"spread": (1260, 708), "recap": (1140, 641), "bridge": (1504, 846),
         "pair": (1448, 814), "plate": (1344, 756), "lower third": (1920, 1080)}
PRINT_SLOTS = json.loads((Path(__file__).resolve().parents[2] / "renderer/src/printLayouts.json").read_bytes())
SLOTS.update({name: (w, h) for name, (_, _, w, h) in PRINT_SLOTS.items()})
MIN_ART = .25
MIN_RETAINED = .8
MAX_FAMILY_SHARE = .4
MIN_WORDS = 7
MIN_COPY = .8
MIN_LINE = .4
WINDOW_SECONDS = 60
MAX_USES = 2


def art_share(gray: np.ndarray, layout: str) -> float:
    """Robust bounds of dark marks inside the contained image, excluding paper margins."""
    h, w = gray.shape
    width, height = SLOTS[layout]
    scale = min(width / w, height / h)
    y, x = np.where(gray < 170)
    if not len(x):
        return 0.
    def span(v):
        return np.ptp(np.percentile(v, [.5, 99.5])) + 1
    return float(span(x) * span(y) * scale**2 / (1920 * 1080))


def tokens(text):
    return re.findall(r"[\w]+(?:['’.-]\w+)*", text.casefold())


def copy_score(text, words):
    shown = tokens(text)
    if len(shown) < MIN_WORDS:
        return 0.
    spoken = [token for w in words for token in tokens(w.word)]
    return SequenceMatcher(None, shown, spoken, autojunk=False).find_longest_match().size / len(shown)


def visible_lines(b, plan, fps):
    if plan.get("layout") in PRINT_SLOTS:
        # Match DirectedPrint: timing markers and held narration are never captions.
        if plan["layout"] in {"duet", "crossing"}:
            yield plan["left"], 0 if plan["layout"] == "crossing" else plan["hit"], b.id
            yield plan["right"], plan["second"], b.id
        elif plan["layout"] == "figures":
            for i, chip in enumerate(b.data_payload["recap_chips"]):
                yield chip["label"], plan["second"] if i else 0, b.id
        return
    yield b.headline, 0, b.id
    if not plan:
        # Legacy lower thirds suppress cues with substantial headline overlap.
        if b.cues:
            cue = b.cues[0]
            key = re.findall("[a-z]{4,}", cue.trigger_phrase.lower())
            title = set(re.findall("[a-z]{4,}", b.headline.lower()))
            if not key or sum(w in title for w in key) < len(key) / 2:
                at = cue.resolved_frame
                yield cue.trigger_phrase, max(0, at - b.start_frame) if at is not None else round(.34*b.duration_frames), b.id
        return
    for i, a in enumerate(plan["accents"]):
        if a.get("echo") or (i == 0 and plan["layout"] in {"bridge", "pair"}):
            continue
        yield a["text"], a["at"], a["beat"]


def family(layout, plan=None):
    """Classify by composition, ignoring changes in layout name and title position."""
    if layout == "detail" and plan and plan.get("lens"):
        return "magnified detail"
    w, h = SLOTS[layout]
    fraction = w * h / (1920 * 1080)
    if fraction <= .5:
        return "title + inset"
    return "full bleed" if fraction >= .9 else "paired subjects"


def check_stills(sb: Storyboard, assets: Path, *, baseline=None, measurements=None):
    from engine.qa.post_render import Finding, _gray, _held

    by_id = {b.id: b for b in sb.beats}
    history = defaultdict(deque)
    families = defaultdict(list)
    run = []
    out = []
    for b in sb.beats:
        p = b.data_payload
        if _held(b):
            continue
        if (b.visual_component != VisualComponentType.MEDIA_OR_3D_HERO
                or p.get("asset_kind") == "video" or not p.get("asset_file")):
            run.clear()
            continue
        plan = p.get("hero_direction") or {}
        layout = plan.get("layout", "lower third")
        start = b.start_frame
        time = start / sb.fps
        if layout in SLOTS:
            group = family(layout, plan)
            families[group].append(b)
            if run and run[-1][0] != group:
                run.clear()
            run.append((group, b.id))
            if len(run) >= 3:
                out.append(Finding("family_run", "fail",
                                   f"{group} x{len(run)} in a row from {run[0][1]}", b.id, time))
        else:
            run.clear()
        uses = history[layout]
        while uses and start - uses[0].start_frame >= WINDOW_SECONDS * sb.fps:
            uses.popleft()
        uses.append(b)
        if len(uses) > MAX_USES:
            out.append(Finding("layout_window", "fail",
                               f"{layout} x{len(uses)} in {WINDOW_SECONDS}s ({', '.join(a.id for a in uses)})",
                               b.id, time))
        path = assets / Path(p["asset_file"]).name
        gray = _gray(path, 320) if path.is_file() else None
        if gray is None or layout not in SLOTS:
            out.append(Finding("art_unmeasured", "fail", f"Check {layout} / {path.name}", b.id, time))
        else:
            area = art_share(gray, layout)
            if measurements is not None:
                measurements[b.id] = area
            previous = (baseline or {}).get(b.id)
            if previous and area < MIN_RETAINED * previous:
                out.append(Finding("art_shrink", "fail",
                                   f"{area/previous:.2f}x baseline ({previous:.1%} to {area:.1%}) below {MIN_RETAINED}x",
                                   b.id, time))
            if area < MIN_ART:
                out.append(Finding("small_art", "fail", f"Art bounds {area:.1%} below {MIN_ART:.0%}", b.id, time))
        for text, at, owner in visible_lines(b, plan, sb.fps):
            words = [w for w in by_id[owner].words if start + at - sb.fps <= w.end_frame
                     and w.start_frame < min(start + b.duration_frames, start + at + 5 * sb.fps)]
            score = copy_score(text, words)
            line_length = sum(len(tokens(w.word)) for w in by_id[owner].words)
            if score >= MIN_COPY and len(tokens(text)) >= MIN_LINE * line_length:
                out.append(Finding("spoken_copy", "fail", f"{score:.0%} verbatim | {text}", b.id,
                                   (start + at) / sb.fps))
    total = sum(map(len, families.values()))
    for group, members in families.items():
        if len(members) > MAX_FAMILY_SHARE * total:
            out.append(Finding("family_share", "warn",
                               f"{group} on {len(members)}/{total} stills ({len(members)/total:.1%})",
                               members[0].id, members[0].start_frame / sb.fps))
    return out
