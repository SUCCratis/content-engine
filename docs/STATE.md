# Project State

## Current Milestone
Engine rebuild after an external critic review of episode 1 (6:57 cut). Phase 1 of 4 done (uncommitted): honest data binding + fact-aware writer.

## Verified Working
- `uv run pytest -v`: 44/44 passing; `cd renderer; npx tsc --noEmit`: 0 errors.
- Phase 1 (uncommitted): `engine/narrative/data_inventory.py` builds the only numbers a chart/stat may show; scripts carry `Data:` refs; binder rewritten (no topic keywords, no +52.6% fallback, no invented "+" on shares); writer prompt gets the inventory + budget (used refs marked across chapters) and lost its auto-insurance examples; `validate_data_bindings` runs before the critic and after binding. Demo runs (`--demo-llm`, chapter 1 and all) pass the new gate.
- `StatCallout`: no "Verified national trend..." meter, figure lands within 0.6 s, never swaps the headline for the chapter title (checked on rendered stills).
- Gemini TTS voiced all 60 beats: 12,501 frames (416.7 s), cues 60/60. b23 fell back to proportional timing (Whisper matched <60% of its script).
- Assets 30/30 in `episodes/auto-insurance-m3a/assets/` (media git-ignored; provenance per file in `assets/NOTES.md`):
  - 14 crops of real source pages (screenshots in `assets/_sources/`), 4 dossier-typeset cards, 7 ink heroes, b01/b67 Blender, b06/b34/b56 reused from chapter 1.
  - Old chapter-1 files archived in `assets/_archive_ch1/`. `.gitignore` now ignores asset images in subfolders too.
  - Generators and the Blender scenes live in `.scratch/visuals/` (git-ignored); brief in `.scratch/visuals/BRIEF.md`.
- b34 fixed: the 22.6% was misattributed to Captive.com; it is the BLS CPI motor vehicle insurance 12-month change, April 2024 (checked against the BLS API). Corrected in `01_dossier.json` (fact_2), `03_script.md`, `04_storyboard.json`, and the card.

## Broken / Open Issues
- Episode 1's `03_script.md` has no `Data:` lines, so it now fails validate-script by design; it needs the phase-4 rewrite.
- Shared code still has domain-specific bits: the BLS-attribution term list in `linter.validate_provenance`.
- Recording studio merged into main (`ca38452`; see `docs/recording-studio.md`): `engine record` teleprompter page, takes, delivery notes, Gemini coach, `AUDIO_PROVIDER=recorded` + `S2S_PROVIDER`. Teleprompter reader skips `Data:` lines. Not yet tried: real mic, coach, real ElevenLabs output. 55 tests pass, tsc clean.
- `align` extra pins `onnxruntime<1.24` on Python 3.10 (no cp310 wheels after that).
- Grounded dossier facts (`verified_by_code: false`) are never checked against the page they cite; that is how the b34 error got through. 4 of 9 facts in this episode are still unchecked.
- Critic's 4 POLISH items (b01, b08, b09/b10, b43) left as is by user choice.
- Listen to b23 for off-script speech.

## TODO (agreed, not started)
- **Source check for grounded facts** (`engine/research/` + linter, with tests):
  1. Dossier stage fetches each grounded fact's URL and searches the page text for the value ("22.6%", "22.6 percent", rounding); stores the sentence as `evidence_quote`; status found / not found / couldn't fetch.
  2. A beat citing a "not found" fact fails pre-flight; "couldn't fetch" warns and is listed in `YOUR_TASKS.md` for a manual check.
  3. Compute series-derived facts (e.g. monthly 12-month-change peaks) from BLS/FRED in code instead of quoting news.
  4. Feed `evidence_quote` to clipping crops and to the critic prompt.
  - Then run it on this episode's 4 unchecked facts.

## Plan (agreed)
2. Post-render QA: deterministic checks (duplicate visuals, clipping text cut off, component runs), then optional model keyframe review.
3. Variation: per-channel visual grammar in channel YAML, per-episode seed, writer plans 3–5 custom scenes.
4. Rebuild episode 1: rewrite script with `Data:` lines, tighten (cut 4:43 repeat, ~30 s ending, clichés), re-crop clippings (cut-off text; b-clips at 4:16, 1:16, 6:12 contradict narration).
5. Recording studio done (try it with a real mic); 6. user records, speech-to-speech, final render.

## Next Concrete Task
Phase 2: post-render QA gate.
