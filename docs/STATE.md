# Project State

## Current Milestone
Milestone 3B + Producer Task Sheet (`YOUR_TASKS.md` & `status` CLI) + Gemini TTS provider — verified, NOT yet committed.

## Verified Working
- `uv run pytest -v`: 25/25 passing (pipeline suite + `tests/test_gemini_tts.py`: prompt/rate helpers, custom `voice_` vs prebuilt routing, head-click/tail-burst stripping, cache key per voice/style, provider config errors).
- `cd renderer; npx tsc --noEmit`: 0 errors.
- `AUDIO_PROVIDER=gemini_tts` (`engine/audio/gemini_tts_provider.py`, reuses `GEMINI_API_KEY`, model `GEMINI_TTS_MODEL`). Rationale for every cleanup rule: `docs/audio-gemini-tts.md`.
- `get_audio_provider()` no longer silently falls back to Edge-TTS: a chosen provider with a missing key/path, or an unknown `AUDIO_PROVIDER`, raises `AudioProviderConfigError`. The provider is built only inside the `audio` stage, so `--from previews` runs need no TTS key.
- Audio stage uses the live channel YAML `audio` block, not the snapshot frozen in `04_storyboard.json`.
- `YOUR_TASKS.md` auto-refreshes at `storyboard`, `previews`, `render`, and `uv run python -m engine status episodes/<slug>` (`--open` supported).
- Offline Chapter 1 render previously verified (`episodes/auto-insurance-m3a/final/video_16x9.mp4`, 12/12 cues).

## Broken / Open Issues
- AGENTS.md working copy dropped the committed handoff/hygiene rules (git status at start, pytest+tsc before ending, PowerShell `;`, never commit media/DBs). Confirm whether intentional.
- `strip_head_artifact` fine pass may clip a soft opening consonant; spot-check a beat starting with p/t/k by ear.
- Gemini response with `candidates=None` raises `TypeError` and is not retried.
- `YOUR_TASKS.md` hero filenames render as `` `assets/b01_hook.mp4 (or .png)` `` (alt extension inside the code span).

## Next Concrete Task
Commit the task-sheet + Gemini TTS work. Then drop the 3 clippings + 2 hero clips + thumbnail into `episodes/auto-insurance-m3a/assets/`, check `uv run python -m engine status episodes/auto-insurance-m3a`, and re-run `--from audio --to render --demo-llm --no-open` (from `audio` so the Gemini voice is used).
