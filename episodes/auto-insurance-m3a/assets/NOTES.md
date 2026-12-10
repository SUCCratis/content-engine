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
- `thumbnail.png` is the creator's own image (made outside this pipeline; car badge removed), resized to 1280x720. Text shown: "+52.6%" (dossier: SETE 2019->2026) and "2019". The red arrow is illustrative, not to scale; the right-hand bar is labelled "NOW".
- Our earlier pipeline version ("THE 52.6% TRAP") is kept in the scratch folder only.
