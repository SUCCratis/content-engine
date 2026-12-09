# Project State

## Current Milestone
Milestone 3B — Visual Craft, Chart Fixes, Media Drop-In Pipeline & Audio Bed (COMPLETE & VERIFIED) + Dual-Agent Sync & Git Baseline.

## Verified Working
- `uv run pytest -v`: 13/13 passing (FRED CSV/CAGR/rebasing, false BLS provenance block, `gemini-4-neon` `ThinkingConfig` + 503 fallback, spoken homophone sanitization, manual `--script-mode manual` stub/wrapper stripping, SHA-256 TTS cache, raw `.md` `[CUE ` isolation regression test, Vertex redirect resolution, grounded thumbnail & art-direction checks, `compute_nice_ticks` rounded intervals, `stage_episode_assets` manifest + ambient WAV bed).
- `cd renderer; npx tsc --noEmit`: 0 errors.
- Global `MACRO SIGNAL` / `DATA BRIEF` slide-deck chrome removed from `EditorialPaperCanvas`; per-beat `EditorialSourceFootnote` renders only on `data_chart` and `editorial_clipping` beats.
- Mechanical chart & layout fixes verified across all 4 shot types in `episodes/auto-insurance-m3a/previews/` (14 PNGs visually inspected) and offline Chapter 1 render (`episodes/auto-insurance-m3a/final/video_16x9.mp4`, 131.4s / 3,942 frames, 12/12 cues matched, ducked ambient bed verified).
- Dual-agent sync & Git baseline initialized: `CLAUDE.md` (`@AGENTS.md`), updated `AGENTS.md` handoff rules, refreshed `README.md`, `.gitignore` hardened against media/preview bloat, clean `main` branch commit.

## Broken / Open Issues
- None blocking Milestone 3B.

## Next Concrete Task
Drop real editorial clippings (`b04`, `b07`, `b11`) and editorial photo / Blender 3D hero clips (`b01`, `b12`) into `episodes/auto-insurance-m3a/assets/` and re-run `--from previews --to render --demo-llm` (or scale to Chapters 2–5).
