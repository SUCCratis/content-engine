# Project State

## Current Milestone
Engine rebuild after an external critic review of episode 1 (6:57 cut). Phases 1 and 2 done; the voice moved to the producer's ElevenLabs clone.

## Verified Working
- `uv run pytest -v`: 63/63 passing; `cd renderer; npx tsc --noEmit`: 0 errors.
- Phase 1 (committed `5fa7d64`): charts and stat cards bind only their own dossier data via `Data:` refs; `validate_data_bindings` gates it.
- Recording studio merged (`ca38452`, docs in `docs/recording-studio.md`); not yet tried with a real mic.
- Voice (committed `69334e8`): per-channel ElevenLabs model and settings. Macro Signal = producer's clone `jbNcfiw5EihtdCAetct6` on `eleven_v4_turbo`; `eleven_v4` for the opener, the last beat and beats marked `Voice: key` (writer may mark up to 3). Settings 0.47 stability / 0.23 style / 0.78 similarity. Gemini-judged tests: v4 family 7–8/10 vs 6.7 for tuned multilingual_v2; settings barely change v4's delivery. Samples in `episodes/auto-insurance-m3a/voice_samples/` (git-ignored).
- Writer's opener rule now demands an open loop (no "Open your…/Imagine…"); the critic fails bland openers.
- Phase 2 (uncommitted): `engine/qa/` post-render QA. Runs after every render and via `engine qa episodes/<slug>`; writes `06_qa_report.md`; never blocks.
  - Free checks: same data on two stat/bar/line beats, same-looking picture beats (16x16 dHash), >3 same-component beats in a row, back-to-back identical headlines, repeated narration, re-said figures, final chapter > 45 s, clipping images whose layout crop hides ink.
  - On the current render: catches the 18 repeated figures, the 4:43 re-said $4.9B/$10B (b43) and the 59 s ending. No false crops (assets have margins).
  - Optional AI frame review (`--review ollama:<model>` or `gemini`, or `QA_REVIEW` in `.env`). Local `qwen3.8:27b`: ~7–15 s/beat, ~6 min for 30 picture beats. Caught all 3 known bad clippings (b12 mismatch, b39 contradiction, b59 as partial); 5 other "partial" warns; 1 false "cut-off" (b10); missed b12's cut-off text.

## Broken / Open Issues
- Episode 1's `03_script.md` has no `Data:` lines, so it fails validate-script by design; it needs the phase-4 rewrite.
- No episode voiced yet with the clone/v4 mix; listen for seams between Turbo and v4 beats.
- Domain-specific bits in shared code: the BLS-attribution term list in `linter.validate_provenance`.
- `align` extra pins `onnxruntime<1.24` on Python 3.10.
- Grounded dossier facts (`verified_by_code: false`) are never checked against their page (how the b34 error got through); 4 of 9 facts in this episode unchecked.
- QA review prompt: may still over-flag "partial"; Vega/OCR first-pass filter not tried (27B was good enough).

## TODO (agreed, not started)
- **Source check for grounded facts**: fetch each grounded fact's URL, find the value on the page, store `evidence_quote`; "not found" fails pre-flight, "couldn't fetch" warns in `YOUR_TASKS.md`; compute series-derived facts from BLS/FRED; feed `evidence_quote` to clipping crops and the critic.

## Plan (agreed)
3. Variation (slim): per-channel visual grammar in channel YAML, per-episode seed, writer plans 3–5 custom scenes.
4. Rebuild episode 1: rewrite script with `Data:` lines and the new opener rule, tighten (cut the 4:43 repeat, ~30 s ending), replace clippings b12/b39/b59, re-voice once with the clone, render, then `engine qa --review ollama:qwen3.8:27b`.

## Next Concrete Task
Phase 3 (slim): channel visual grammar + writer-planned custom scenes.
