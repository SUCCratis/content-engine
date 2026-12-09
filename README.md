# Multi-Channel Adaptive Content Engine

An AI-aided, data-verified **programmatic content intelligence and Print Editorial 16:9 video production engine** (zero AI-generated video slop).

## Core Workflow (Milestone 3B)
1. **Opportunity Radar & Channel Routing:** Scans Wikimedia Pageviews, Hacker News, and optional YouTube Outliers (`engine/radar/`), scores commercial RPM, routes topics to declarative Channel Characters (`channels/*.yaml`), and incubates emergent niches in SQLite (`output/engine.db`).
2. **Grounded Research (`01_dossier.json`):** Pulls live macro series from FRED CSV, BLS Public API v1, and World Bank + Gemini Search Grounding (`engine/research/`), resolves Vertex redirects to canonical publisher URLs, and computes deterministic deltas, CAGR, and rebased series in Python.
3. **Spoken-First Script & Hard QA Gates (`02_script_prompt.md` → `03_script.md`):** Supports both automated writer generation (`--script-mode auto`) and manual/external-agent script handoff (`--script-mode manual`), enforced by `engine/narrative/critic.py` and `engine/narrative/linter.py` (`HardLintError`).
4. **Word-Synced Audio, Cue Aligner & Music Bed:** Synthesizes narration with SHA-256 beat caching (`edge_tts`, `elevenlabs`, or `local_file`), aligns `[CUE ...]` keyframes (`05_cues.json`), and mixes cue SFX plus a ducked ambient music bed (`channels/<slug>/music/`).
5. **Print Editorial 16:9 Remotion Renderer (`renderer/`):** Renders `1920x1080` 30fps video (`final/video_16x9.mp4`), `1280x720` thumbnail, and beat preview PNGs (`previews/`) with Warm Paper `#F4F1EA` typography, `nice()` axis ticks, per-beat source footnotes, and drop-in media/custom scene support (`episodes/<slug>/assets/`, `episodes/<slug>/custom/`).

---

## Setup

### 1. Python Environment
```powershell
uv sync --extra dev
```

### 2. Remotion Renderer
```powershell
cd renderer
npm install
cd ..
```

### 3. Environment Variables (`.env`)
Copy `.env.example` to `.env`:
- **LLM (`LLM_PROVIDER`):** `demo` (offline \$0 testing), `gemini` (`GEMINI_API_KEY` + tiered `LLM_FAST_MODEL`, `LLM_WRITER_MODEL`, `LLM_WRITER_FALLBACK_MODEL`), or `claude` (`ANTHROPIC_API_KEY`).
- **Audio (`AUDIO_PROVIDER`):** `edge_tts` (free neural TTS with `WordBoundary` sync), `elevenlabs` (`ELEVENLABS_API_KEY`), or `local_file` (`LOCAL_AUDIO_PATH`).
- **Optional Radar:** `YOUTUBE_API_KEY` enables YouTube outlier detection.

---

## Key Commands

```powershell
# List active/proposed Channel Characters, scan trends, and route niches
uv run python -m engine.cli channels
uv run python -m engine.cli radar --live
uv run python -m engine.cli route --seed-emergent

# Initialize and run a resumable staged episode
uv run python -m engine.cli init <slug> --topic "..." --channel macro_signal
uv run python -m engine.cli run episodes/<slug> --from dossier --to storyboard --script-mode auto --target-minutes 7 --chapter 1 --no-open
uv run python -m engine.cli run episodes/<slug> --stage script --script-mode manual
uv run python -m engine.cli run episodes/<slug> --from validate-script --to render --demo-llm

# Tests & type-checking
uv run pytest -v
cd renderer; npx tsc --noEmit
```

---

## Working with Antigravity & Claude Code

This repo is configured so **Antigravity** and **Claude Code** share the exact same context without bloating Git or duplicating rules:
- **`AGENTS.md` (single source of truth):** Loaded automatically by Antigravity. Holds the folder map, commands, invariants, and handoff protocol.
- **`CLAUDE.md` (1-line bridge):** Contains `@AGENTS.md` so Claude Code auto-loads the exact same instructions without duplication. Always edit `AGENTS.md`, never `CLAUDE.md`.
- **`docs/STATE.md` (rolling snapshot, <60 lines):** Overwritten in place at the end of verified work (never appended) with current milestone status, verified checks, and the next concrete task.
- **Lean Git & GitHub hygiene:** `.gitignore` excludes `.venv/`, `node_modules/`, `.env`, `output/`, SQLite DBs, audio/render binaries (`*.mp4`, `*.mp3`, `*.wav`), `episodes/*/previews/`, `episodes/*/assets/` media drop-ins, and `renderer/public/episode_assets/`. Both agents run `git status -s; git log -n 5 --oneline` on session start and commit clean milestones cleanly.
