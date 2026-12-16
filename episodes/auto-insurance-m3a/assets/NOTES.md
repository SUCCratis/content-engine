# Asset notes: auto-insurance-m3a (chapter 1)

## Required credit (paste into the video description)
This work is based on "Electronic Car Key" (https://sketchfab.com/3d-models/electronic-car-key-9e80efbaba8740288a77dcd165c3dedb) by neeb17 (https://sketchfab.com/neeb17) licensed under CC-BY-4.0 (http://creativecommons.org/licenses/by/4.0/)

Used in `b01_hook.mp4`. The model's blue swoosh badge texture was replaced with a plain grey disc (it is out of view anyway).

## CC0 sources (no credit required)
- Poly Haven `lebombo` HDRI (2k): window daylight for b01.
- Poly Haven `stationery_supplies` (pen) and `round_spectacles` (glasses): b01 props. Glasses lens material replaced with plain glass; lenses reshaped slightly convex for caustics.
- ambientCG `Paper003` (2K-JPG maps only): desk, envelope and bill paper fibre.
- Fonts: Newsreader, DM Sans, IBM Plex Mono (Google Fonts, OFL), used to typeset clippings.

## Provenance decisions
- b04: every value is from `01_dossier.json` series (2019 and 2026 index levels, % change, rebased 2019 = 100 row). "2026" is Jan-Oct, footnoted.
- b07: 22.6% and "April 2024" from `fact_2`. Headline/body copy is our own wording; no outlet name, masthead or quote.
- b11: generic rate-filing covers and a declarations page; no figures, insurer names or state seals.
- b01: the dossier has no dollar amounts, so the bill shows no digits; amounts are ink bars.
- No baked-in "Source:" lines; the renderer adds per-beat footnotes.

## Working files (scratch, not in repo)
Blender scene and generators live in the session scratchpad (`scratchpad/blender/hero_b01.blend`, `scratchpad/assets/*.py`).

## Thumbnail
- `thumbnail.png` = `thumbnail_c.png` ("THE HIDDEN BILL": gavel on a crumpled fender; no figures), chosen 12-13 after round-3 reviews (C: Click & Hook PASS, Visual PASS; A: Visual FAIL).
- The creator's own earlier image ("+52.6%" / "2019", car badge removed) is kept at `_replaced/thumbnail_creator_own.png`.
- Our earlier pipeline version ("THE 52.6% TRAP") is kept in the scratch folder only.


## Visual batch (side chat): clippings, typeset cards, ink heroes
Contact sheet: `.scratch/visuals/contact_sheet_all.png`. Generators: `.scratch/visuals/assets/{crops,typeset,heroes}.py`. Crops are unedited screenshot regions (only ochre highlight + paper framing added).

### A. Real clippings (sources in `assets/_sources/`)
- b08_body_shop_opener: ccc, FAQ "What major trends..." answer (repair complexity driven by vehicle technology).
- b10_one_in_four: ccc, bullet list, highlight "Total loss frequency reached 23.1% of claims".
- b12_aluminum_bonding: ccc, "Vehicle technology and an aging car parc..." (ADAS/calibration/repair complexity). Page says nothing about aluminum or bonding; closest passage.
- b19_total_loss_threshold: ccc, "Total loss frequency continues to rise" (repair vs replacement economics).
- b21_loss_severity: ccc, "larger share of claims entering the system have higher-severity outcomes".
- b59_fleet_turnover_lockin: ccc, headline + bullets, highlight "12 million fewer vehicles 6 years old or newer".
- b23_bridge_courtroom: iii, article headline banner.
- b25_social_inflation (b28): iii, opening paragraph (accidents, repair and medical costs, then "another factor ...: litigation"). No figures; the page never uses "social inflation". 12-12: replaced the old crop, which began mid-sentence ("That figure is ...") and showed $143.6B-$173.1B that the narration never says.
- b28_excess_defined: iii, "Putting a Price on the Litigation Trend", "excess value" definition.
- b30_liability_swell: iii, Bugbee quote on claim severity / litigation activity.
- b62_litigation_pressure: iii, closing "legal system abuse ... rising liability costs". No third-party litigation funding text on the page; closest passage.
- b39_chapter4_bridge: riskins, headline + dek (no chapter stamp).
- b49_long_awaited_turn: riskins, "best underwriting performance since 2021" (headline already carries "Signs of Long-Awaited Improvement").
- b42_multi_year_deficit: captive, headline, "Top $10 Billion" highlighted.

### B. Typeset (all numbers read from 01_dossier.json)
- b04_annual_climb: BLS index 2019-2026, rebased row, 6.2% CAGR computed from the series.
- b37_dual_squeeze: 23.1% (mech_2) and $337B / $274.8B-$337B (mech_3).
- b45_commercial_stackup: $31,537 (fact_5, 2025), $4.9B (mech_1, 2024).
- b47_capital_pool: $4.9B, $10B+ (src_4), simple shared-capital diagram.

### C. Ink heroes (b12.py panels; b11/b29/b46 new line drawings, no real data)
b07, b24, b40, b58, b11, b29, b46. b67 (Blender) not started; needs user go-ahead.

### D. Blender hero
- b67_household_squeeze.png: `hero_b01.blend` copied to `.scratch/visuals/blender/hero_b67.blend`; new camera `CAM_b67` (40 mm, low 3/4 angle, DOF on the bill), Cycles 128 samples, 1920x1080. Same b01 scene and credits (neeb17 key model, CC-BY; see top of this file). No new figures.

### Revisions (Directory review request)
- b49_long_awaited_turn: article photo removed. Now two separate real crops on paper: headline + dek, and the highlighted "best underwriting performance since 2021" passage (they are not contiguous on the page).
- b08, b10, b12, b19, b21, b59 (ccc): re-cropped tight (highlight line + 1-2 context lines), ~2.1x. The right edge is torn, so some lines end mid-sentence; the visible words are unedited. b59 no longer includes the page headline: it shows bullets 2-4, highlight on "12 million fewer vehicles 6 years old or newer".
- b25, b28, b30, b62 (iii): re-cropped tight, ~1.9x, full lines.
- b37_dual_squeeze: right card label is now "LIABILITY LITIGATION (AUTO + GENERAL)", because the $337B excess-loss figure covers auto and general liability insurers (dossier mech_3).
- Generators: `.scratch/visuals/assets/crops.py`, `typeset.py`. Contact sheet: `.scratch/visuals/contact_sheet_fixes.png`.

## b34 correction (main chat)
- The 22.6% (April 2024) is not in the Captive.com article (checked against the screenshot). It is the BLS CPI motor vehicle insurance 12-month change, CUUR0000SETE, April 2024 vs April 2023 (839.077 / 684.166), the 2024 peak. Verified live from the BLS API.
- `b34_april_2024_peak.png` regenerated by `.scratch/visuals/assets/b34.py` with neutral wording (no "renewal rates" or "drivers" framing). Source fixed to BLS in `01_dossier.json` (fact_2), `03_script.md` and `04_storyboard.json`.

## 2026-12-16 — Still illustrations and spoken reveals

**Decision.** Start with stills. The December 14 props contain 21 still heroes among 52 active pictures, covering 180.8 seconds. The earlier viewer review's four-stat run had already changed to a custom scene. Producer notes b14, b23 and b39 still pointed to a common problem. The slow pan and title strip gave almost every picture the same rhythm. On b14 the headline overlap filter also removed the second action, “bolted back on.”

- Stage each still after cuts and holds in `engine/packaging/hero_direction.py`. Use existing headlines, spoken cues, timed words and already-bound recap figures. Leave the picture in place through a hold. Its next line can change the emphasis. No changes to the script, dossier, art, voice, SFX or final MP4.
- `StillHero.tsx` renders five arrangements. This pass used 9 side-by-side spreads, 7 centered plates, 2 paired actions, 2 transitions and 1 two-figure recap. Existing video, missing-asset and legacy props paths remain available. Non-paired recap lists retain the original overlay.
- First review found paper edges, a split that suggested the wrong vehicle was responsible for the larger claim, and a partially hidden truck. Lifted paper whites before blending, kept participle-led phrases together and required a clear strip of paper between two subjects for a half reveal. Checked b26 (split) and b44 (whole).
- QA now fails adjacent identical still layouts even across holds. Applied to the two props files, the check found 9 repeats before and 0 after. It compares staged layouts, not whether two different drawings convey the same idea. Future successful exports save a matching `video_16x9.props.json` beside the video for QA. The general component-run warning at b23 and repeated chart warning at b31 remain.

**Local evidence.** [All 56 matched frame pairs](../previews/hero-study/index.html) and [three examples](../previews/hero-study/comparison.png). The original `main_props.json` supplied the baseline. The comparison copy under `previews/hero-study/props.json` adds the direction plan. The stills are from Remotion MainVideo at identical frame numbers. The six-second before clips come from the existing export, and the after clips use the same staged audio. Audio comparison measured zero sample offset across three windows per clip.

| Moment | Before | After | What to watch |
|---|---|---|---|
| b14 | [Clip](../previews/hero-study/before-3189.mp4) | [Clip](../previews/hero-study/after-3189.mp4) | “hammered” at 3178 and “bolted” at 3208 each get a reveal |
| b26 | [Clip](../previews/hero-study/before-6275.mp4) | [Clip](../previews/hero-study/after-6275.mp4) | The gavel arrives as the argument moves to the courtroom at 6334 |
| b39 | [Frame](../previews/hero-study/before/element-10562.png) | [Frame](../previews/hero-study/after/element-10562.png) | Two existing recap figures flank the drawing |

**Verification.** All 56 revised frames reviewed. 123 tests passed and the renderer type-check passed. $0 spent. The full episode was not re-exported. The original QA and viewer reports still describe earlier renders.

## 2026-12-16 — Verification tooling only

- [Annotated sheet](../previews/beat-check/sheet.png) compares the exported MP4 with the ce641ac planner on the same staged timeline. [QA](../previews/beat-check/qa.md) and [frame manifest](../previews/beat-check/checks.json) cover the round. No visual edits or paid calls.
- The 14% minimum uses the central 99% of dark marks on each axis, scaled into the artwork slot. This isolates the two smallest compositions, b39 and b49. It estimates the subject footprint, not pixel coverage.
- Require 7 displayed words, 80% contiguous verbatim overlap with nearby timed words, and displayed length at least 40% of the spoken line. This excludes short labels and the short excerpt within b39's longer argument. b27, b46, b51, b55, b61 and b63 fail.
- Third or later use within a rolling 60 seconds fails, ignoring held beats. The original lower third triggered 15 times. The current plate triggers once at b68 after b61 and b65. These defaults are calibrated on this episode only.
- All 16 annotated samples matched the four-second preview clips. A no-change b14 replay against the saved baseline produced identical images. Keep this baseline directory for the next round.

## 2026-12-16 — Producer thresholds supersede the first calibration

- [Revised contact sheet](../previews/beat-check-v2/sheet.png) uses the same 16 beat IDs, clip ranges and sampled frames. [Episode QA](../previews/beat-check-v2/qa.md) covers all 21 still heroes. No visual or audio changes.
- Fail below 25% of frame area or below 80% of the same beat's baseline art area. The sheet has 16 shrinkage failures and 14 below the floor. b26 and b65 clear only the floor. The approximation measures ink bounds using the staged artwork and each layout's image slot.
- Slots occupying at most half the frame form one title-and-inset family across spread, plate and recap. It covers 17/21 stills (81%), above the 40% warning threshold. No family run reached three consecutive pictures. Holds are skipped and a different active picture type interrupts a run.
- Keep the exported MP4 as the reference for shrinkage until accepted. For comparisons between rounds, beat-check-v2/checks.json now saves per-beat art shares. The earlier report lacks these measurements.

## 2026-12-16 — Art-first stills and detail review

- [V3 contact sheet](../previews/beat-check-v3/sheet.png) compares the same 16 beats with v2. Keep the illustration large and reveal a detail, a contrast or a short label on the spoken cue. Leave self-explanatory prints untitled. The renderer and QA share layout geometry. The producer thresholds are unchanged.
- [Episode QA](../previews/beat-check-v3/full-episode-qa.md) found zero failures across 57 active pictures, down from 46. The 21 stills retain at least 88.7% of original art area and cover at least 30% of the frame by estimated ink bounds. Two warnings remain for the b23 component run and b31 chart reuse. The original MP4 stays untouched.
- b03 is a workbench illustration. All 14 source clippings bypass still direction. Keep b39 as drawn because the two dossier figures flank the illustration without covering it.
- Reviewed all six enlargements. Keep the stain at b49 and stamp at b61. Favor crisp interior features over peripheral texture. Rechecked four corrected crops on rendered frames, showing the gavel head at b04, exposed electronics at b25, gavel and scales at b27 and red ledgers at b63. Refreshed the two affected sheet rows and clips. Detail selection uses image contrast and still needs visual review.
- Local verification passed all 128 Python tests and the renderer type check. No paid calls.
