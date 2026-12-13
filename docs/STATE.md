# Project State

## Current Milestone
Phase 4: episode 1 (auto-insurance-m3a) revised after the Gemini review and the producer's decisions; re-voiced by passage and re-rendered 2026-12-13 with edit cuts, intro sting (0:58, 3 s) and end card (6.8 s): 8:16, floor 8:05 +12 s; QA pass, 1 warn. Round-3 viewer review fixes applied (see REVIEW_TODO.md). All of it committed 12-13 (one commit after `7e066d4`).

## Verified Working
- `uv run pytest -v`: 89/89 passing; `cd renderer; npx tsc --noEmit`: 0 errors.
- Post-render QA: pass, 0 fail, 1 warn (b31 4:06 repeats b02's data, see below).
- Frames checked in previews and in the final MP4: stat cards, chart footers and markers, 4 custom scenes, b25 art, b24 clipping, thumbnail A.
- Committed: phase 1 data binding, per-channel ElevenLabs voice, phase 2 post-render QA, recording studio.
- Tested (now committed): `engine thumbnail`, `engine art`, `engine watch`, phase 3 slim (visual_grammar, custom scenes, shot mix), SFX budget, ledger/overlap fixes, and this round:
  - stat cards (`render_bridge.apply_stat_ledger`): previous figure only, every row has its own source and a label without its figure
  - footers (`chartUtils.dedupeSourceNames`): publishers listed once; multi-dataset charts show names only; threshold marker takes the primary line colour
  - `engine/audio/pacing.py`: rests between beats planned from script structure (800 ms chapter turns, ~620 after stat cards/key beats, ~560 after a question, 200 inside a thought, ~320 +/- 50 otherwise); only silence changes, clips stay cached
- Episode: C1-C4, B6 script lines re-voiced (6 beats); b22, b40, b61, b66 now `Voice: key`; 1,200 characters voiced in total. b25 redrawn (generic car, no roof pods). Thumbnail A: stamp removed, car shifted right (`assets/thumbnail_a.png`; originals in `assets/_replaced/`). Custom scenes fixed (A4, B1, B2, calendar for C5). b24 clipping starts at "While underwriting...".
- Round 2 (Opus review of this round + second Gemini viewer review, thumbnails A and C, ~$0.50): b28 clipping re-cut (opening paragraph, no figures; old crop began mid-sentence with unspoken $143.6B-$173.1B); b22 scissors blocks resized and line moved behind them; stat-card new row no longer shifts the row above when it lands; CourtroomExcessGap guards a cue on the first word. Measured heard gaps between beats: 0.20-0.97 s, median 0.48 s.
- Review checklist: `episodes/auto-insurance-m3a/REVIEW_TODO.md` (round 1 all marked; round 2 at the bottom, open items need a call).

- 12-13 human-style editing (all free, voice clips reused):
  - `engine/packaging/edit_cuts.py`: picture changes on words (late/L-cut after a figure or inside a thought, early/J-cut, gap at chapter turns), capped at 0.8 s; cues stay on their own picture; applied at staging
  - channel `bookends`: 3 s intro sting after the cold open (chapter 1), end card (YouTube end-screen space; 6 s since round 3), `min_runtime_seconds: 485` printed at the audio stage and a QA fail under it
  - `audio.voice_by: passage` now on for macro_signal (approved): 24 takes (12 new, 5,476 characters voiced; 12 single-line takes reused from the beat cache). Word counts matched the script in every take (native timings); Whisper transcript vs script 98.7%, no gap > 2 words. Passage delivery is ~15 s tighter than per-line clips.

- Round 3 (12-13): 3:11 factual fix (index peaked 2025; one passage re-voiced, 450 chars); b37 card redrawn without figures; intro paper-slide sound removed (read as a breath); end card 6 s; new `Visual: hold` script line (previous picture stays up; renderer skips the beat, QA picture checks skip it) on b13, b24, b45, b64, b66: 24 cards -> 19.

## Broken / Open Issues
- b31 (4:01) and b02 (0:08) still look alike. Re-basing b31/b21 to 2022 = 100 was not done: those figures are not in the dossier (on-screen numbers must come from it). Needs a decision, or a dossier series for it.
- Viewer-review leads not acted on (script changes, each a small paid re-voice; producer's call): say 23.1% once, merge the 4:39-5:35 rate-hike cards into one chart, cross-subsidy caveat at 7:07, intro earlier (~0:18), cut b42 (55%), small blueprint labels at 0:54.
- Stale `final/video_16x9.mp4.*.remotion-in-progress` (490 MB, from an earlier aborted render) can be deleted.
- Claude Code plugins named in AGENTS.md (Remotion skills, blender-director, watch-video) are not available in Antigravity; the engine itself needs none of them.
- Old 03_script edits mean the critic hasn't seen the final wording (all runs used `--demo-llm`).
- b02 chart now stays on screen ~12 s (its line is longer).
- Grounded dossier facts are never checked against their page. Domain-specific BLS term list in `linter.validate_provenance`. `align` extra pins `onnxruntime<1.24` on Python 3.10.

## TODO (agreed, not started)
- **Source check for grounded facts and mechanisms**: fetch each URL, find the claim on the page, store `evidence_quote`; not found fails pre-flight; feed quotes to clipping crops and the critic.

## Next Concrete Task
Episode committed 12-13 with thumbnail C ("THE HIDDEN BILL") and b51 (6:30) redrawn (platform scales). Final render 8:16. Before any upload: brainstorm channel setup and posting strategy with the producer (list in episodes/auto-insurance-m3a/REVIEW_TODO.md, "Before the first upload"). Queued after the commit: Graphify setup + AGENTS.md usage section (request from the "btw: Graphify readiness" chat).
