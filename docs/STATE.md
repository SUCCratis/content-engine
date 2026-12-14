# Project State

## Current Milestone
Phase 4 — **Foliograph** (`@foliograph`, monogram `FG`, internal slug `macro_signal`) Phase A launch complete and Episode 1 (`auto-insurance-m3a`) published with 3-way A/B thumbnail Test & Compare. Next up: Phase B pipeline hardening before generating Episode 2 (`homeowners-insurance`).

## Verified Working
- `uv run pytest -v`: 109/109 passing; `cd renderer; npx tsc --noEmit`: 0 errors; `graphify update .` synced.
- **Channel Brand (`channels/macro_signal.yaml`):** `name: Foliograph`, `monogram: "FG"` (internal `slug: macro_signal` unchanged).
- **Rendered Brand Kit (`engine brand macro_signal`):**
  - `channels/macro_signal/brand/avatar.png` (800×800 crimson `#C62E24`, Newsreader 800 `FG`, `-6px` kerning).
  - `channels/macro_signal/brand/banner.png` (2560×1440 double archival frame, centered 1546×423 safe zone, `Foliograph` + italic *"Every figure on screen names its source."*).
- **Episode 1 (`auto-insurance-m3a`):**
  - `final/video_16x9.mp4` (`15,682` frames = `8:42`, `OutroCard` = `Foliograph`, `06_qa_report.md` = `PASS · 0 fail · 2 warn`).
  - Test & Compare pack (5/5 visual QA PASS): `assets/thumbnail_slot_a.png` (`TOTALED FOR THIS?`), `thumbnail_slot_b.png` (`WHO YOU’RE PAYING`), `thumbnail_slot_c.png` (`WHY IT STUCK` + `b02_inflation_gap` divergence chart).
  - `engine/packaging/publish_package.py` + `09_publish_package.md`: updated to plain human YouTube description format (zero em dashes, zero bullet clutter, live `Foliograph` name from YAML, 5 chapters, 12 verified URLs, neeb17 CC-BY-4.0 credit).
- **Pipeline upgrades shipped:** `BrandAssets.tsx`, `ThumbnailChartComposition.tsx`, `ThumbnailArtComposition.tsx` (`2px` Light-Mode inset hairline + Newsreader serif + curly apostrophes), `engine brand`, `engine package`, and live-YAML brand sync in `engine/episode.py`.

## Broken / Open Issues
- `b31` (4:17) and `b02` (0:08) share the same series (minor Ep 1 QA warn).
- `b23`–`b27` has 4 `MediaOr3DHero` illustrations in a row (minor Ep 1 QA warn).

## TODO (Phase B — before Episode 2 `homeowners-insurance`)
- **Source check for grounded facts and mechanisms:** fetch each URL, find the claim on the page, store `evidence_quote`; fail pre-flight if missing.
- **Packaging / YPP linter checks:** enforce custom-scene floor, clipping cap, and title/thumbnail non-duplication pre-flight.
- **Episode 2 (`homeowners-insurance`):** target Day 10–14 drop with a 4s spoken end-screen bridge and wire Ep 1's end screen to Ep 2.

## Next Concrete Task
Start Phase B pre-flight hardening (`evidence_quote` source verifier + YPP/packaging linter checks), then initialize and generate Episode 2 (`episodes/homeowners-insurance`).
