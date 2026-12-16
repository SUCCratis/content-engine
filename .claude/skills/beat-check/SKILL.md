---
name: beat-check
description: Compare selected episode beats with a previous render, inspect 360p previews and run deterministic offline visual QA during a motion design iteration.
---

Run from the repo root after audio, assets, custom scenes and main_props.json are staged. Use the existing final/video_16x9.mp4 as baseline. No voice, art generation or model calls.

```powershell
uv run python -m engine.qa.beat_check episodes/<slug> --beats b14,b26 --out episodes/<slug>/previews/round-1
```

Choose active beat prefixes or full IDs. Use `--beats flags` for current failures. The command replans stills from the staged picture timeline. It does not rebuild scripts or restage new assets. Keep the staged assets and custom registry aligned with this episode.

For a matched comparison after editing, repeat the same beat list with `--before episodes/<slug>/previews/round-1 --out episodes/<slug>/previews/round-2`. Preserve the baseline directory. Use a fresh baseline if the timeline changes.

Review sheet.png and the narrated MP4s using the repo's delegated media inspection rule. Check qa.md for the full episode and checks.json for before/after metrics and sampled frames. Exit 1 with a completed sheet means a selected beat failed. A renderer error or missing sheet needs investigation. If flags finds no active failures, no new sheet is generated. This preview runs mechanical checks without full-video duplicate frame sampling. A clean preview cannot replace final export QA.

Compare the estimated area of the drawing against both 25% of the frame and 80% of its own baseline area. The export comparison uses the staged image and exported layout. For changing artwork use a baseline captured before the edit. The measurements in checks.json preserve each beat's area across later edits. Older reports without these measurements need a fresh baseline.

Count all active still heroes for the episode family warning (>40%). The side-by-side, centered and recap compositions use the same title-and-inset family. Three consecutive pictures in a family fail. Holds do not interrupt a run, while other active picture types do. Review both per-beat failures and the episode warning in qa.md.
