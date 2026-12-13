# Project State

## Current Milestone
Phase 4: episode 1 (`auto-insurance-m3a`) polished against all 30 producer review notes (`8:17`, QA pass); local Graphify code/docs knowledge graph, `AGENTS.md` context-hygiene rules, and reusable `episode-polish` skill committed and pushed to `origin`.

## Verified Working
- `uv run pytest -v`: 97/97 passing; `cd renderer; npx tsc --noEmit`: 0 errors.
- Local Graphify (`graphify-out/`): built with `gemini-3.5-flash-lite` (1,480 nodes, 4,381 edges, 55 communities, 110 code/doc source files, 0 episode/media files); `post-commit` hook active.
- Committed & pushed to `origin`: `engine review` (`e2a7f82`), 30-note episode 1 polish pass (`2662f35`), Graphify + context-hygiene setup (`ef90603`), and reusable `episode-polish` skill (`.agents/skills/episode-polish/SKILL.md` + `.claude/skills/episode-polish/SKILL.md`).

## Broken / Open Issues
- `b31` (4:03) and `b02` (0:08) still share the same series (re-basing `b31` to `2022 = 100` was deferred since those figures are not in the dossier).
- Stale `final/video_16x9.mp4.*.remotion-in-progress` (490 MB from an earlier aborted render) can be deleted.
- Old `03_script.md` edits mean the LLM critic hasn't seen the final wording (runs used `--demo-llm`).
- Grounded dossier facts are not yet fetched/verified against their source page (`evidence_quote`). Domain-specific BLS term list in `linter.validate_provenance`.

## TODO (agreed, not started)
- **Source check for grounded facts and mechanisms:** fetch each URL, find the claim on the page, store `evidence_quote`; fail pre-flight if missing.

## Next Concrete Task
Have the producer watch `episodes/auto-insurance-m3a/final/video_16x9.mp4` (`uv run python -m engine review episodes/auto-insurance-m3a`) to confirm the 30 fixes landed cleanly, then brainstorm channel setup and posting strategy (`episodes/auto-insurance-m3a/REVIEW_TODO.md`).
