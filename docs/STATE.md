# Project State

## Current Milestone
Phase 4 — **Foliograph** (`@foliograph`, monogram `FG`, internal slug `macro_signal`) Phase A launch complete (Episode 1 `auto-insurance-m3a` published) and **Phase B pre-flight hardening complete** (uncommitted, awaiting review). Ready to initialize Episode 2 (`homeowners-insurance`).

## Verified Working
- `uv run pytest -v`: 119/119 passing (+10 new offline pre-flight eval tests in `tests/test_preflight_evals.py`); `cd renderer; npx tsc --noEmit`: 0 errors; `graphify update .` synced (1669 nodes, 4868 edges).
- **Phase B Stage 1 — Grounded `evidence_quote` Verifier (`engine/models.py`, `engine/research/verifier.py`, `engine/episode.py`):**
  - Backward-compatible `evidence_quote: str = ""` added to `FactItem` and `MechanismNode`.
  - `verify_dossier_evidence()` fetches each unique `source_url` once via `httpx` with per-episode disk cache + manual `_sources/` snapshot overrides (`episodes/*/_sources/` gitignored), extracts plain text via stdlib `html.parser`, locates verbatim anchor-matched sentences, and strictly verifies any `LLM_FAST_MODEL` fallback quote in Python via `is_verbatim_substring()`.
  - Fails loudly (`EvidenceVerificationError`) on missing/mismatched claims, HTTP >=400, timeouts, and Cloudflare/paywall interstitials with actionable remediation.
  - Wired into live `dossier` stage (`research_and_verify`) and enforced at `validate-script` pre-flight (`validate_evidence_quotes`) for `research_mode == "live_grounded"`.
- **Phase B Stage 2 — YPP & Packaging Pre-Flight Gates (`engine/models.py`, `engine/narrative/linter.py`):**
  - `validate_shot_mix()` enforces strict active `editorial_clipping` cap (`<= 8`, configurable via `visual_grammar.max_editorial_clippings`), `stat_callout` anti-clustering (no `>= 3` stat cards in any 5-beat active window), and `custom_scenes_per_episode` floor (`len(beats) >= 12`).
  - `validate_title_thumbnail_duplication()` fails if episode `title` and any `thumbnail_concepts[].text_overlay` repeat a numeric figure or exceed 60% content-word overlap.
  - Both gates run unconditionally in `lint_storyboard_hard()` before any paid `LLM_CRITIC_MODEL` call.
- **Episode 1 (`auto-insurance-m3a`) Live Audit (`$0`, `llm=None`):**
  - `01_dossier.json`: 5 code-verified skipped, 7 web claims verified verbatim (`fact_5`, 3 AAA ADAS, S&P CR, AM Best liability CR, `mech_1`), 5 real failures caught (`fact_1`/`fact_3`/`fact_4` misattributed to commercial-auto article, `mech_3` misattributed to 2015–2024 auto-only Triple-I blog, `mech_2` `ir.cccis.com` read timeout).
  - `04_storyboard.json`: caught 9 active `editorial_clipping` beats (> 8 cap) and Concept 1 (`RATES UP 52.6%`) repeating title figure `52.6`.

## Broken / Open Issues
- Phase B changes are uncommitted pending user review of verification artifacts.
- Episode 1 minor QA warns remain historical (`b31`/`b02` shared series; `b23`–`b27` hero run).

## Next Concrete Task
After user reviews and approves commit of Phase B hardening, initialize and generate Episode 2 (`episodes/homeowners-insurance`) with a 4s spoken end-screen bridge and wire Ep 1's end screen to Ep 2.
