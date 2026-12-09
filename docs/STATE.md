# Project State

## Current Milestone
Milestone 3B + Producer Task Sheet + Gemini TTS + Whisper word alignment — committed. Episode 1 (auto-insurance-m3a, chapter 1) audio is final; visuals wait on producer assets.

## Verified Working
- `uv run pytest -v`: 39/39 passing (pipeline suite, `tests/test_gemini_tts.py`, `tests/test_word_aligner.py`, `tests/test_render_lock.py`).
- GitHub: private repo `SUCCratis/content-engine`, `main` tracks `origin/main`.
- Pre-render lock check (`ensure_output_replaceable` in `render_bridge.py`): if `final/video_16x9.mp4` is open in a player, the run fails immediately (before the audio/preview stages) with a clear message instead of an EPERM after the full render.
- Empty Gemini TTS responses (no candidates/parts) are retried with backoff; after the last retry, `EmptyTTSResponse` names the finish reason.
- `AGENTS.md` updated: handoff rules restored (commit/push only on request), parallel-chat rule (main chat owns STATE.md), tools & plugins, audio invariant #7, asset provenance rule.
- `.gitattributes`: LF everywhere (CRLF for .ps1/.bat/.cmd), media marked binary; no more line-ending warnings.
- `cd renderer; npx tsc --noEmit`: 0 errors (last checked before the aligner work; no renderer TS changes since).
- `AUDIO_PROVIDER=gemini_tts`; key from `GEMINI_TTS_API_KEY`, falling back to `GEMINI_API_KEY`. Every cleanup rule is explained in `docs/audio-gemini-tts.md`.
- `get_audio_provider()` never silently falls back to Edge-TTS (missing key/path or unknown provider raises `AudioProviderConfigError`); built only inside the `audio` stage. Audio stage uses the live channel YAML voice.
- Word timing (`engine/audio/word_aligner.py`, faster-whisper `base.en` on CPU, optional `align` extra): script words get measured times; `WORD_ALIGNER=auto|whisper|off`. On auto-insurance-m3a all 12 clips aligned, 12/12 cues matched, cue frames moved -0.47 s to +1.07 s vs estimates.
- Unscripted-tail trim (`find_unscripted_tail`): Gemini's off-script "Except the..." after b04 was cut; only b04 flagged of 12. Verified by transcribing 0:43-0:50 of the final video.
- Cache meta stores `timing_source` + `align_version` (`ALIGN_VERSION=2` in `timeline.py`); older clips re-processed once with no TTS calls.
- Final render shows a rich progress bar (`_run_remotion_with_progress` in `render_bridge.py`), confirmed on a real render.
- Final video: `episodes/auto-insurance-m3a/final/video_16x9.mp4`, 142.3 s, 4,269 frames.

## Broken / Open Issues
- `align` extra pins `onnxruntime<1.24` on Python 3.10 (no cp310 wheels after that).

## Next Concrete Task
Producer: drop the 6 assets from `episodes/auto-insurance-m3a/YOUR_TASKS.md` into `assets/`, then `uv run python -m engine run episodes/auto-insurance-m3a --from previews --to render --demo-llm --no-open`. Engine: chapter 2+ so one run produces the full ~7-minute episode; then a `tech_shift` episode.
