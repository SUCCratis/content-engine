"""Recording studio: beat-by-beat teleprompter recorder, per-take delivery notes, paragraph splitting."""

from engine.studio.notes import TakeMetrics, analyze_take, format_notes
from engine.studio.script_source import ScriptBeat, load_script_beats
from engine.studio.takes import TakeStore

__all__ = [
    "ScriptBeat",
    "TakeMetrics",
    "TakeStore",
    "analyze_take",
    "format_notes",
    "load_script_beats",
]
