"""Beats to narrate: from 04_storyboard.json, or 03_script.md when there is no storyboard yet."""

from __future__ import annotations

import json
import re
from dataclasses import dataclass
from pathlib import Path

from engine.narrative.script_io import strip_script_wrappers

_BEAT_HEADER = re.compile(r"^##\s*Beat:\s*([A-Za-z0-9_\-]+)(.*)$")
_DURATION = re.compile(r"duration\s*=\s*([\d.]+)\s*s", re.I)
# Header lines under a beat in 03_script.md; anything else (except cues) is narration.
_META_KEYS = {
    "chapter", "headline", "sublabel", "source", "sourceurl", "datasetordate",
    "visualdirection", "data", "voice", "visual", "component", "customcomponent", "scenebrief", "assetfile",
    "recap", "highlightband",
}


@dataclass(frozen=True)
class ScriptBeat:
    id: str
    narration: str
    target_seconds: float = 6.0
    chapter: str = ""


def _from_storyboard(path: Path) -> list[ScriptBeat]:
    data = json.loads(path.read_text(encoding="utf-8"))
    return [
        ScriptBeat(
            id=b["id"],
            narration=b.get("narration", "").strip(),
            target_seconds=float(b.get("target_seconds") or 6.0),
            chapter=b.get("chapter_label", ""),
        )
        for b in data.get("beats", [])
    ]


def parse_script_beats(text: str) -> list[ScriptBeat]:
    """Light 03_script.md reader: beat id, narration and duration only."""
    beats: list[ScriptBeat] = []
    cur: dict | None = None

    def flush() -> None:
        if cur is not None:
            beats.append(
                ScriptBeat(
                    id=cur["id"],
                    narration=" ".join(cur["lines"]).strip(),
                    target_seconds=cur["dur"],
                    chapter=cur["chapter"],
                )
            )

    for line in strip_script_wrappers(text).splitlines():
        s = line.strip()
        m = _BEAT_HEADER.match(s)
        if m:
            flush()
            d = _DURATION.search(m.group(2))
            cur = {"id": m.group(1), "lines": [], "dur": float(d.group(1)) if d else 6.0, "chapter": ""}
            continue
        if cur is None or not s or s.startswith("[CUE") or s.startswith("#"):
            continue
        key, sep, val = s.partition(":")
        if sep and key.replace(" ", "").lower() in _META_KEYS:
            if key.strip().lower() == "chapter":
                cur["chapter"] = val.strip()
            continue
        cur["lines"].append(s)
    flush()
    return [b for b in beats if b.narration]


def load_script_beats(episode_dir: Path) -> list[ScriptBeat]:
    ep = Path(episode_dir)
    sb = ep / "04_storyboard.json"
    if sb.exists():
        return _from_storyboard(sb)
    script = ep / "03_script.md"
    if script.exists():
        beats = parse_script_beats(script.read_text(encoding="utf-8"))
        if beats:
            return beats
    raise FileNotFoundError(
        f"No 04_storyboard.json or narrated 03_script.md in {ep}. Run the script/storyboard stages first."
    )
