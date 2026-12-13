# Project State

## Current Milestone
Phase 4: episode 1 (`auto-insurance-m3a`) polished against all 30 producer review notes from `08_producer_notes.md`, re-voiced on Group 1 only (`b02`–`b05`), redrawn on 6 hero illustrations, and re-rendered 2026-12-13 (`8:17`, 14,919 frames, floor `8:05` +12 s; QA pass, 0 fail, 1 warn).

## Verified Working
- `uv run pytest -v`: 97/97 passing; `cd renderer; npx tsc --noEmit`: 0 errors.
- Post-render QA (`06_qa_report.md`): **PASS**, 0 fail, 1 warn (existing `b31` 4:03 repeats `b02` data).
- Committed locally (unpushed):
  - `engine review` (`engine/review/`, CLI, `AGENTS.md`, 7 tests in `tests/test_review_notes.py`).
  - 30-note polish pass: `MediaOr3DHero` title-jump + `b01` fade + pan/accent + `Recap:` chips (`b39`); `StatCallout` range track (`b29`), 10×10 share grid (`b12`), sparkline + contrast (`b06`), open ascending columns (`b09`); `EditorialClipping` `HighlightBand:` (`b11`); `RankedBarBreakdown` vertical mode (`b17`); `MultiSeriesChart` inline series tags + legend chips (`b21`); opaque `IntroSting` + framed `OutroCard`; `ThreeCostFloorsStack` rising floor (`b67`); held-beat SFX suppression + chapter `paper_slide` removal + Dm9 bookend stings; 6 text-free art redraws (`b07`, `b27`, `b32`, `b44`, `b55`, `b63`); natural spoken Group 1 re-voice (`b02`–`b05`).

## Broken / Open Issues
- `b31` (4:03) and `b02` (0:08) still share the same series (re-basing `b31` to `2022 = 100` was deferred since those figures are not in the dossier).
- Stale `final/video_16x9.mp4.*.remotion-in-progress` (490 MB from an earlier aborted render) can be deleted.
- Old `03_script.md` edits mean the LLM critic hasn't seen the final wording (runs used `--demo-llm`).
- Grounded dossier facts are not yet fetched/verified against their source page (`evidence_quote`). Domain-specific BLS term list in `linter.validate_provenance`.

## TODO (agreed, not started)
- **Source check for grounded facts and mechanisms:** fetch each URL, find the claim on the page, store `evidence_quote`; fail pre-flight if missing.

## Next Concrete Task
Have the producer watch the polished `episodes/auto-insurance-m3a/final/video_16x9.mp4` (via `uv run python -m engine review episodes/auto-insurance-m3a`) to confirm the 30 fixes landed cleanly, push when requested, then brainstorm channel setup and posting strategy (`episodes/auto-insurance-m3a/REVIEW_TODO.md`, "Before the first upload").
