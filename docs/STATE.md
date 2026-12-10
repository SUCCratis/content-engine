# Project State

## Current Milestone
Multi-Chapter Scripting (Chapters 1–5) + Adversarial Critic Gate (`gemini-4-hydrogen`) + Audit Guardrails — implemented and verified.

## Verified Working
- `uv run pytest -v`: 44/44 passing (zero live LLM/TTS calls; includes `test_multi_chapter_scripting_and_validation` and `test_task_sheet_channel_agnostic_and_critic_dimension_strict`).
- `cd renderer; npx tsc --noEmit`: 0 errors.
- Multi-chapter scripting (`engine/narrative/compiler.py`, `script_io.py`, `critic.py`, `cli.py`, `episode.py`):
  - `--chapter` defaults to `all` (`None`), generating 5 chapters sequentially with rolling prior context, unique beat IDs, duplicate-ID validation, and per-chapter pacing breakdown in `build_adversarial_critic_prompt()`.
  - `CriticDimension.dimension` locked to exact 4 `Literal` dimension names (`engine/models.py`).
  - `engine/narrative/task_sheet.py` uses channel-agnostic artifact guidance; `AGENTS.md` updated with `--chapter` default and docs/domain-agnostic guardrails.
- `episodes/auto-insurance-m3a/` script & storyboard (`03_script.md`, `04_storyboard.json`, `04_asset_briefs.md`, `YOUR_TASKS.md`) passed `gemini-4-hydrogen` Critic Gate with `VERDICT: SHIP` (4/4 `PASS`, 60 beats, 6m 21s total, 47.5s Chapter 1).

## Broken / Open Issues
- `align` extra pins `onnxruntime<1.24` on Python 3.10 (no cp310 wheels after that).
- Old pre-polish files in `episodes/auto-insurance-m3a/assets/` (`b01_hook.mp4`, `b04_gap_meaning.png`, `b07_april_2024_peak.png`, `b11_greedy_myth.png`, `b12_bridge.mp4`) do not match the new 60-beat IDs and must be archived/remade before rendering.

## Next Concrete Task
Archive/replace stale assets in `episodes/auto-insurance-m3a/assets/` per `YOUR_TASKS.md` (30 drop-ins + thumbnail), run `--stage audio` to lock beat timings, then `--stage previews` and `--stage render`.
