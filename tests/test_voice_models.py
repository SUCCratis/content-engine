"""Per-beat ElevenLabs model choice: Turbo base, crisper key model on opener, ending and `Voice: key`."""

from __future__ import annotations

from pathlib import Path

from engine.audio.timeline import _beat_cache_key, beat_channel_audio
from engine.config import EngineSettings
from engine.models import Beat, ChannelAudio, FactGraph, ShotType, Storyboard, ThumbnailSpec, VisualComponentType
from engine.narrative.script_io import parse_script_md_strict, write_script_md
from engine.router import load_channels


def _beat(bid: str, act: str = "act2", voice: str = "") -> Beat:
    return Beat(
        id=bid,
        act=act,
        shot_type=ShotType.EDITORIAL_CLIPPING,
        narration=f"Narration for {bid}.",
        visual_component=VisualComponentType.EDITORIAL_ARTIFACT,
        headline=bid,
        voice=voice,
    )


def test_key_beats_use_key_model_and_rest_use_base() -> None:
    audio = ChannelAudio(elevenlabs_model="eleven_v4_turbo", elevenlabs_key_model="eleven_v4")
    beats = [_beat("b1", act="hook"), _beat("b2"), _beat("b3", voice="key"), _beat("b4", voice="eleven_x"), _beat("b5", act="payoff")]
    models = [beat_channel_audio(audio, b, i, len(beats)).elevenlabs_model for i, b in enumerate(beats)]
    assert models == ["eleven_v4", "eleven_v4_turbo", "eleven_v4", "eleven_x", "eleven_v4"]
    # Without a key model every beat (except explicit ids) stays on the base model.
    plain = ChannelAudio(elevenlabs_model="eleven_v4_turbo")
    assert beat_channel_audio(plain, beats[0], 0, 5).elevenlabs_model == "eleven_v4_turbo"
    # The model is part of the clip cache key, so switching models re-voices the beat.
    k_turbo = _beat_cache_key("elevenlabs", audio, "same text")
    k_v4 = _beat_cache_key("elevenlabs", audio.model_copy(update={"elevenlabs_model": "eleven_v4"}), "same text")
    assert k_turbo != k_v4


def test_voice_line_round_trips_through_script_md(tmp_path: Path) -> None:
    settings = EngineSettings.load()
    macro = {c.slug: c for c in load_channels(settings.channels_dir)}["macro_signal"]
    sb = Storyboard(
        run_id="voice_rt",
        title="T",
        topic="T",
        channel_profile=macro,
        thumbnail_spec=ThumbnailSpec(headline="T", stat_badge="", subtext=""),
        beats=[_beat("b01_hook", act="hook"), _beat("b02_reveal", voice="key")],
    )
    path = write_script_md(sb, tmp_path / "03_script.md")
    assert "Voice: key" in path.read_text(encoding="utf-8")
    parsed, errors = parse_script_md_strict(path, FactGraph(topic="T", hook_thesis="T", facts=[]), macro, "voice_rt", existing=sb)
    assert [b.voice for b in parsed.beats] == ["", "key"]
    assert all("Voice" not in b.narration for b in parsed.beats)
