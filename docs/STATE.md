# Project State

## Current Milestone
Phase 4: episode 1 (`auto-insurance-m3a`) completed Polish Pass 3 (`8:42`, 57 beats, QA PASS with 0 fails / 2 warns) and is launch-ready pending a final producer eyeball pass: the external critic already passed Click & Hook, Writing/Voice/Pacing, and YPP Monetization Risk, and Pass 3 resolved the sole remaining Visual Execution blank-hold issue via systemic `Visual: cut on <phrase>` cuts at $0 cost.

## Verified Working
- `uv run pytest -v`: 100/100 passing; `cd renderer; npx tsc --noEmit`: 0 errors; `graphify update .`: 1,508 nodes / 4,416 edges.
- Systemic engine & renderer improvements verified:
  - `engine/packaging/edit_cuts.py` + `engine/narrative/script_io.py`: added `Visual: cut on <phrase>` to delay any beat's incoming picture cut onto an exact contiguous spoken phrase in `beat.words` while stretching the previous visual underneath (respecting cue-clearance & `MIN_SHOT_FRAMES` guards, zero TTS impact, round-tripping through `03_script.md` and ignored by teleprompter).
  - `renderer/src/types.ts` (`wordLocalFrame`) + `CustomScene.tsx`: custom scenes lock bar/panel reveals directly to spoken `beat.words` timestamps (immune to J/L cuts and phrase-locked cuts).
  - `compiler.py` (`_is_share_stat`) + `StatCallout.tsx`: waffle grid strictly gated on `stat_kind: "share"`; muted-baseline range bar; right-side `MiniSeriesPanel`.
  - `pacing.py` + `timeline.py` + `macro_signal.yaml`: removed 3s post-hook dead air (`intro_seconds: 0`), tightened cadence, and subtracted MP3 trailing silence.
  - `critic.py` + `linter.py` + `verifier.py` + `thumbnail.py`: consecutive `CustomScene` preservation, `custom_scene` shot-mix counting, fixed comparison subtitle, consolidated thumbnail hierarchy, and `out_png.resolve()`.
- Episode 1 (`auto-insurance-m3a`) rendered (`final/video_16x9.mp4`, `15,682` frames = `8:42`, `QA: pass, 0 fail, 2 warn`):
  - Phrase-locked incoming cuts verified in `main_props.json` and 8/8 before/after stills: `b15` on `"In AAA's repair study"` (`01:52.93`), `b35` on `"S&P Global"` (`04:55.23`), `b36` on `"onto drivers' bills"` (`05:16.03`), `b54` on `"in 2024"` (`06:58.40`).
  - Removed empty dashed placeholder boxes on `AdasRepairBreakdown` and `CommercialLiabilitySplit` and staged `CombinedRatioTurnaround` axis/break-even/legend draw-in cleanly across 2.2s.
  - Retained Pass 2 fixes: 19/19 word-synced chart cues, `b16` duplicate sentence removed with closing sensor cutaway hold on `b15`, triptych art on `b05`, and `AcvThresholdRule` on `b20`.

## Broken / Open Issues
- `b31` (4:17) and `b02` (0:08) share the same series (minor QA warn).
- `b23`–`b27` has 4 `MediaOr3DHero` illustrations in a row (minor QA warn).

## TODO (agreed, not started)
- **Source check for grounded facts and mechanisms:** fetch each URL, find the claim on the page, store `evidence_quote`; fail pre-flight if missing.

## Next Concrete Task
Run a final producer check (`uv run python -m engine review episodes/auto-insurance-m3a`) or external critic check (`uv run python -m engine watch episodes/auto-insurance-m3a`), then publish when ready.
