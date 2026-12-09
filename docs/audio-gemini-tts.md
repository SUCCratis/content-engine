# Gemini TTS — why the audio code looks the way it does

Provider: `engine/audio/gemini_tts_provider.py` (`AUDIO_PROVIDER=gemini_tts`; key from `GEMINI_TTS_API_KEY`, falling back to `GEMINI_API_KEY` when empty).
Every rule below was found by measuring real output; don't "simplify" them away without re-measuring.

| Rule | Why (observed 2026-12-09) |
|---|---|
| Voice IDs starting `voice_` go in `VoiceConfig(voice=...)`; names like `Charon` go in `prebuilt_voice_config` | Custom voices made in AI Studio (aistudio.google.com/generate-speech) are separate from the presets. An unknown `voice_` ID gets a 404, so the API doesn't silently swap in a default. |
| `GEMINI_TTS_MODEL` defaults to `gemini-3.8-flash-tts` | The 2.5 preview TTS models don't take custom voices. |
| `gemini_style` is empty by default | The model reads any style prefix **aloud** (a 10-word line took 10.3 s with one and 4.0 s without). |
| `strip_tail_artifact` cuts the end of every clip | Gemini appends a ~170 ms static burst at -6 dB (two bursts with a dip between). It's identical in every clip and audible as "TV channel-change" noise. |
| `strip_head_artifact` replaces ffmpeg's leading `silenceremove` | Every clip opens with a ~5 ms near-full-scale click. `silenceremove` latched onto it and kept it. |
| Word timings use `proportional_word_timings` | Gemini returns no word timestamps. Cues are spread evenly over each beat. |
| Cache key in `timeline._beat_cache_key` has a version tag (`edgefix5`) | Change the tag whenever the cleanup changes; otherwise stale cached clips (with glitches) are reused. |
| Audio stage takes `channel.audio` from the live channel YAML (`episode.py`) | `04_storyboard.json` freezes a channel snapshot at compile time. Before this fix, voice changes never reached existing episodes: every "custom voice" run was really `Charon`. |

## Operating notes
- After changing voice or provider, re-run with `--from audio`. Starting at `--from previews` reuses the old narration.
- Verify the voice by ear with a single line before a full episode; checking pitch alone couldn't tell the custom voice from `Charon`.
- Remotion `EPERM ... rename` on render means `final/video_16x9.mp4` is open in a player.
