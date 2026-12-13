---
name: episode-polish
description: >-
  Use this skill when polishing a rendered episode from producer review notes
  (08_producer_notes.md) or post-render QA (06_qa_report.md). Guides triage into
  free renderer/SFX fixes vs. paid art redraws and script re-voices, cost gates,
  cache-safe re-voicing, subagent visual inspection, preview checks, and final QA.
---

# Episode Polish Workflow

Channel- and topic-agnostic runbook for resolving timestamped review notes on any rendered episode (`episodes/<slug>`).

## 1. Triage Notes & Cost Approval Gate
1. Read `episodes/<slug>/08_producer_notes.md`, `episodes/<slug>/main_props.json` (rendered beat timings/payloads), and `episodes/<slug>/05_cues.json` (aligned SFX cues).
2. Inspect flagged video moments without loading full renders into the main coding thread:
   - Clip ±3s segments around flagged timestamps at full resolution when verifying motion, fades, or SFX timing.
   - Delegate multi-image or clip inspection to a subagent (`inherit` model for editorial/visual review; `flash` only for mechanical checks such as stray text).
3. Group every note into three buckets:
   - **(a) Free fixes:** Remotion component layout/animation, bookends, custom scenes, SFX placement/suppression, chart styling/orientation, and non-spoken `03_script.md` metadata (`Visual:`, `Recap:`, `HighlightBand:`, `VisualDirection:`).
   - **(b) Paid `engine art` redraws:** `MediaOr3DHero` beats needing new text-free illustration art. Never redraw `EditorialClipping` beats (clippings stay real source screenshots).
   - **(c) Paid script re-voices:** Spoken narration edits in `03_script.md` that require TTS synthesis.
4. Present the grouped plan with an **explicit cost estimate** (number of art redraws; affected character count for re-voices) and **wait for producer approval** before running any paid command.

## 2. Apply Free Fixes & Refresh Storyboard Before Art
1. Implement renderer, component, custom scene, and SFX fixes; verify with:
   ```powershell
   uv run pytest -v; cd renderer; npx tsc --noEmit
   ```
2. When updating `VisualDirection:` or visual metadata in `03_script.md`, **clear any stale `AssetFile:` override** pointing to an old filename so the beat is not pinned to a superseded asset.
3. Rebuild `04_storyboard.json` and `04_asset_briefs.md` (zero LLM/TTS calls) so `engine art` reads the updated briefs:
   ```powershell
   uv run python -m engine run episodes/<slug> --from validate-script --to storyboard --demo-llm --no-open
   ```

## 3. Generate & Inspect `engine art` Candidates (Paid)
1. Generate text-free candidates to `episodes/<slug>/assets/_art/` for approved `MediaOr3DHero` beats only:
   ```powershell
   uv run python -m engine art episodes/<slug> --beats <bXX,bYY>
   ```
   (Pass `--size 1K|2K|4K` if requested.)
2. Inspect all candidates via a subagent before applying. Reject or regenerate any candidate that has:
   - Stray/garbled text or ungrounded numbers,
   - Recognizable brand/product look-alikes or imitated publication mastheads,
   - Occlusion/layering errors or unclear visual metaphors.
3. Apply approved candidates (old files are archived automatically to `assets/_replaced/`):
   ```powershell
   uv run python -m engine art episodes/<slug> --beats <bXX,bYY> --apply
   ```

## 4. Cache-Safe Re-Voicing (Paid, Only If Script Changed)
1. Check the channel YAML `audio.voice_by` (`beat` vs `passage`), `passage_max_chars`, and `Voice:` beat overrides (`key` vs base model).
2. Under `voice_by: passage`, inspect how consecutive beats in each chapter group into passages and verify the exact character count of the modified passage(s) before synthesizing—ensure only the edited passage(s) miss cache while all untouched passages reuse cached audio.
3. Re-voice and regenerate previews (or skip `--from audio` and start at `--from previews` if no script, voice, or bookend changes were made):
   ```powershell
   uv run python -m engine run episodes/<slug> --from audio --to previews --demo-llm --no-open
   ```

## 5. Preview Gate, Final Render, & Post-Render QA
1. Inspect `episodes/<slug>/previews/*.png` for **every changed beat** (via a subagent for multi-image batches) before rendering video. Fix any framing, contrast, or layout issues first.
2. Confirm no media player has `episodes/<slug>/final/video_16x9.mp4` open/locked, then render:
   ```powershell
   uv run python -m engine run episodes/<slug> --from previews --to render --demo-llm --no-open
   ```
3. Verify post-render QA (`episodes/<slug>/06_qa_report.md`, or re-run `uv run python -m engine qa episodes/<slug>`): confirm **PASS** (0 fails, runtime at or above the channel's `min_runtime_seconds` floor).
4. Hand off the rendered video for the producer's verification pass:
   ```powershell
   uv run python -m engine review episodes/<slug>
   ```
