# AGENTS.md — Multi-Channel Adaptive Content Engine

## Session Handoff Rule
- **Session start:** Read `docs/STATE.md` before making changes so you know the current milestone, verified state, and open issues.
- **Session end:** Overwrite `docs/STATE.md` (<60 lines) with what was verified, any remaining defects, and the next concrete task.

## Folder Map
```text
channels/              # Declarative Channel Character YAMLs (macro_signal.yaml, tech_shift.yaml) + channels/<slug>/music/
engine/
  __main__.py          # Allows `uv run python -m engine <command>`
  config.py            # .env settings & model tiering (LLM_FAST_MODEL, LLM_WRITER_MODEL, LLM_WRITER_FALLBACK_MODEL)
  models.py            # Strict Pydantic v2 contracts (FactGraph, MetricValue, MechanismNode, CitedSource, Storyboard)
  episode.py           # Resumable staged runner (dossier -> script -> validate-script -> storyboard -> audio -> previews -> render)
  cli.py               # Rich CLI: init, status, run, demo, radar, route, channels
  llm/                 # Role-tiered LLM providers (fast/writer + 503 fallback + Gemini Search Grounding)
  radar/               # Live trend signals (Wikimedia, HN, YouTube Outliers) & RPM scorer
  router/              # Semantic channel classifier & Emergent Trend Incubator
  research/            # Live FRED CSV + BLS Public API v1 + World Bank, Vertex redirect resolution, nice() ticks, verifier
  narrative/           # Spoken-first compiler, 03_script.md IO, Critic, hard Linter, 04_asset_briefs.md, YOUR_TASKS.md
  audio/               # Edge-TTS / ElevenLabs / local WAV with SHA-256 beat cache, Cue Aligner, editorial SFX & ambient music bed
  packaging/           # Remotion render bridge, preview gate, episode_assets/<slug>/ + custom/*.tsx + music bed staging
renderer/              # Remotion 4 (React + TypeScript) Print Editorial 16:9 renderer (zero global slide chrome)
  src/chartUtils.ts    # Wilkinson/D3 nice() axis ticks & per-beat source attribution formatter
  src/components/      # MultiSeriesChart, RankedBarBreakdown, StatCallout, EditorialClipping, MediaOr3DHero, CustomScene
  src/custom_staged/   # Auto-generated registry.ts staging episode-local custom/*.tsx
  public/episode_assets/<slug>/  # Staged beat-matched .png/.jpg/.webp/.mp4/.mov/.webm drop-ins
episodes/<slug>/       # Staged folders (01_dossier .. 03_script .. YOUR_TASKS.md .. assets/ .. previews/ .. final/)
tests/                 # Pytest suite (unit + regression tests, zero live LLM calls)
docs/STATE.md          # Overwrite-only project status snapshot (<60 lines)
docs/audio-gemini-tts.md  # Why the Gemini TTS cleanup/caching code exists — read before touching engine/audio/
```

## Exact Dev, Test, and CLI Commands
- **Install Python env:** `uv sync --extra dev`
- **Install Remotion deps:** `cd renderer; npm install`
- **Run tests:** `uv run pytest -v`
- **Type-check renderer:** `cd renderer; npx tsc --noEmit`
- **Init staged episode:** `uv run python -m engine init <slug> --topic "..." --channel macro_signal`
- **Run Stages 1–4 (auto writer):** `uv run python -m engine run episodes/<slug> --from dossier --to storyboard --script-mode auto --target-minutes 7 --chapter 1 --no-open`
- **Producer task checklist:** `uv run python -m engine status episodes/<slug>` (pass `--open` to launch `YOUR_TASKS.md`)
- **Offline previews + render (zero LLM calls, reuses existing narration):** `uv run python -m engine run episodes/<slug> --from previews --to render --demo-llm`
- **Regenerate narration (after any voice/provider change) + render:** `uv run python -m engine run episodes/<slug> --from audio --to render --demo-llm --no-open`

## Non-Negotiable Invariants
1. **Live Grounded Research & Strict Per-Claim Provenance:** Pull macro series deterministically from FRED CSV and BLS Public API v1; compute deltas, CAGR, and rebased `start_year = 100` series in Python. Resolve Vertex grounding redirects to canonical publisher URLs. Every `MetricValue`, `ChartSeries`, `FactItem`, `MechanismNode`, and `Beat` carries its own `source_name`, `source_url`, and `dataset_or_date`. Never render a global/hardcoded episode `Source:` footer.
2. **Model Tiering & Resilience:** Route fast tasks to `LLM_FAST_MODEL` (`gemini-3.5-flash-lite`) and narrative/scriptwriting to `LLM_WRITER_MODEL` (`gemini-4-neon` with `ThinkingConfig(thinking_level="medium")`, NO legacy `thinking_budget`, NO `temperature`/`top_p`/`top_k` overrides), falling back on 503/429 to `LLM_WRITER_FALLBACK_MODEL` (`gemini-4-hydrogen`).
3. **Strict 4-Field Metric Separation & Cue Isolation:** Separate numeric `value`, short `display_unit`, spaced `display_text`, natural `spoken_text`, and `axis_subtitle`. Every beat in `03_script.md` writes and parses strictly its own deduplicated `[CUE ...]` line(s).
4. **Zero Global Slide Chrome & Print Editorial Craft:** `EditorialPaperCanvas` is a pure Warm Paper `#F4F1EA` surface with tactile paper grain (no global `MACRO SIGNAL` / `DATA BRIEF` header/footer bars). Render per-beat `EditorialSourceFootnote` only on `data_chart` and `editorial_clipping` beats. Use `nice()` rounded axis ticks, shared rebased axes with synchronized x-axis line cursors, collision-safe right-gutter callouts, and a clean 0.8s warm-paper visual settle at ending.
5. **Drop-In Media, `YOUR_TASKS.md`, & Audio Bed:** Keep `04_asset_briefs.md` intact AND auto-refresh `episodes/<slug>/YOUR_TASKS.md` (with automatic `[ ]` → `[x]` `assets/` scanning) on `storyboard`, `previews`, `render`, and `status`. `render_bridge.py` stages `assets/` files into `renderer/public/episode_assets/<slug>/`; `ensure_ambient_music_bed()` generates a cached warm editorial WAV mixed ~-24 dB under voice with 0.5s fade-in and 1.2s fade-out.
6. **Hard QA Gates & Secrets:** `engine/narrative/linter.py` (`HardLintError`) blocks ungrounded thumbnail figures, off-brand art direction, spoken metadata/homophones, AI filler, and false provenance. Always inspect `previews/*.png` before `--stage render`. Never read, print, or commit `.env`.
