"""Stage 5a: Pluggable voice synthesis, cue-word alignment, and procedural SFX."""

from engine.audio.base import AudioProvider, SynthesizedBeat, get_audio_provider
from engine.audio.cue_aligner import align_storyboard_cues, export_cues_json
from engine.audio.sfx_gen import ensure_ambient_music_bed, ensure_sfx_library
from engine.audio.timeline import build_audio_and_timeline

__all__ = [
    "AudioProvider",
    "SynthesizedBeat",
    "get_audio_provider",
    "ensure_ambient_music_bed",
    "ensure_sfx_library",
    "align_storyboard_cues",
    "export_cues_json",
    "build_audio_and_timeline",
]
