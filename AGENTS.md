# AGENTS.md — Multi-Channel Adaptive Content Engine

## Session Handoff Rule (Antigravity & Claude Code)
- **Single source of truth:** `CLAUDE.md` imports `@AGENTS.md`. Edit `AGENTS.md`; never duplicate rules into `CLAUDE.md`.
- **Session start:** Read `docs/STATE.md` and run `git status -s; git log -n 5 --oneline` to see the milestone, verified state, open issues, and any uncommitted work.
- **Session end:** Verify with `uv run pytest -v` and `cd renderer; npx tsc --noEmit`, then overwrite `docs/STATE.md` (<60 lines, overwrite-only, never append) with what was verified, remaining defects, and the next concrete task.
- **Commits:** Commit and push (`origin` = private GitHub repo `SUCCratis/content-engine`) only when the user asks. Never commit `.env`, generated media, previews, audio, or SQLite DBs.
- **Shell:** Windows; PowerShell 5.1 uses `;`, never `&&`/`||`.
- **Parallel chats:** Only the main chat overwrites `docs/STATE.md`. Side chats (visuals, plugins, quick questions) keep notes in their own area (e.g. `episodes/<slug>/assets/NOTES.md`), report to the main chat by message, and don't commit or push. Treat another chat's report as a lead, not a fact: check files or logs before acting on it.

## Folder Map
```text
channels/              # Declarative Channel Character YAMLs (macro_signal.yaml, tech_shift.yaml) + channels/<slug>/music/;
                       #   `visual_grammar` (heroes per chapter, custom scenes per episode, max shot share, illustration style) and `viewer_review` blocks
                       #   `bookends` block: intro sting (after the cold open, the hook, or at the start), end card, `min_runtime_seconds` floor (QA fails under it)
engine/
  __main__.py          # Allows `uv run python -m engine <command>`
  config.py            # .env settings & model tiering (LLM_FAST_MODEL, LLM_WRITER_MODEL, LLM_WRITER_FALLBACK_MODEL, LLM_CRITIC_MODEL)
  models.py            # Strict Pydantic v2 contracts (FactGraph, MetricValue, MechanismNode, CitedSource, Storyboard)
  episode.py           # Resumable staged runner (dossier -> script -> validate-script -> storyboard -> audio -> previews -> render)
  cli.py               # Rich CLI: init, status, run, demo, radar, route, channels
  llm/                 # Role-tiered LLM providers (fast/writer/critic + 503 fallback + Gemini Search Grounding)
  radar/               # Live trend signals (Wikimedia, HN, YouTube Outliers) & RPM scorer
  router/              # Semantic channel classifier & Emergent Trend Incubator
  research/            # Live FRED CSV + BLS Public API v1 + World Bank, Vertex redirect resolution, nice() ticks, verifier
  narrative/           # Spoken-first compiler, 03_script.md IO, Critic, hard Linter, 04_asset_briefs.md, YOUR_TASKS.md
  audio/               # TTS providers (Gemini TTS, Edge-TTS, ElevenLabs, local file, recorded takes), SHA-256 beat cache,
                       #   s2s.py (swappable speech-to-speech: ElevenLabs Voice Changer, take-hash cache),
                       #   word_aligner.py (faster-whisper word timings + off-script tail trim), Cue Aligner, SFX & music bed
                       #   pacing.py (rests between beats planned from script structure: chapter turns, after numbers, inside a thought)
                       #   timeline.py also voices whole passages (`audio.voice_by: passage`) and holds the intro/end-card silence
  studio/              # `record` command: teleprompter recorder, per-take delivery notes, paragraph split, Gemini coach
  review/              # `review` command: local video player with Space/N timestamped notes -> 08_producer_notes.md
  packaging/           # Remotion render bridge (progress bar, pre-render lock check), preview gate, episode_assets staging,
                       #   thumbnail.py (AI art + typeset words), beat_art.py (AI art for illustration beats)
                       #   edit_cuts.py (picture changes on words: J/L cuts, varied by script structure; visual timing only;
                       #   a beat with `Visual: hold` in 03_script.md shows no new picture: the previous one stays up through its line;
                       #   `Visual: cut on <phrase>` delays the incoming cut onto that spoken phrase, stretching the previous picture underneath)
  qa/                  # viewer_review.py = `engine watch`; Post-render QA: repeats, crops, padded ending, optional AI frame review -> 06_qa_report.md
renderer/              # Remotion 4 (React + TypeScript) Print Editorial 16:9 renderer (zero global slide chrome)
  src/chartUtils.ts    # Wilkinson/D3 nice() axis ticks & per-beat source attribution formatter
  src/components/      # MultiSeriesChart, RankedBarBreakdown, StatCallout, EditorialClipping, MediaOr3DHero, CustomScene (receives `wordLocalFrame` from types.ts to sync reveals to spoken words; pair with `Visual: cut on <phrase>` to avoid blank lead-ins)
  src/custom_staged/   # Auto-generated registry.ts staging episode-local custom/*.tsx
  public/episode_assets/<slug>/  # Staged beat-matched .png/.jpg/.webp/.mp4/.mov/.webm drop-ins
episodes/<slug>/       # Staged folders (01_dossier .. 03_script .. 03_critic_report.md .. YOUR_TASKS.md .. assets/ .. previews/ .. final/)
tests/                 # Pytest suite (unit + regression tests, zero live LLM/TTS calls)
docs/STATE.md          # Overwrite-only project status snapshot (<60 lines)
docs/recording-studio.md  # Recording your own narration, delivery notes, speech-to-speech setup
docs/audio-gemini-tts.md  # Why the Gemini TTS cleanup, alignment & caching code exists — read before touching engine/audio/
```

## Exact Dev, Test, and CLI Commands
- **Install Python env:** `uv sync --extra dev --extra align` (`align` = faster-whisper; without it, word timings are only estimated)
- **Install Remotion deps:** `cd renderer; npm install`
- **Offline beat comparison (skill `beat-check`):** `uv run python -m engine.qa.beat_check episodes/<slug> --beats b14,b26` compares the final MP4 with new 360p previews from staged media and replanned stills. Use `--beats flags` for current failures. Output defaults to `previews/beat-check/` (sheet.png, four-second or shorter clips, qa.md and checks.json). Use `--before <previous-check-directory> --out <new-directory>` to compare matching frames across rounds. Selected QA failures return exit 1. Full-video duplicate detection runs only in export QA.
- **Run tests:** `uv run pytest -v`
- **Type-check renderer:** `cd renderer; npx tsc --noEmit`
- **Init staged episode:** `uv run python -m engine init <slug> --topic "..." --channel macro_signal`
- **Run Stages 1–4 (auto writer, all chapters):** `uv run python -m engine run episodes/<slug> --from dossier --to storyboard --script-mode auto --target-minutes 7 --no-open` (pass `--chapter 1` for a single chapter)
- **Producer task checklist:** `uv run python -m engine status episodes/<slug>` (pass `--open` to launch `YOUR_TASKS.md`)
- **Re-render after new assets (reuses narration, zero LLM/TTS calls):** `uv run python -m engine run episodes/<slug> --from previews --to render --demo-llm --no-open`
- **Re-voice + render (only after a script, voice, or provider change):** `uv run python -m engine run episodes/<slug> --from audio --to render --demo-llm --no-open`
  - The same command re-times only (zero TTS calls) after a `bookends` change, since every clip is cached. Switching `audio.voice_by` to `passage` re-voices the whole episode (paid): count the characters first.
- **Post-render QA (runs automatically after render; re-run any time):** `uv run python -m engine qa episodes/<slug>` (add `--review ollama:qwen3.8:27b` for a free local AI frame review, or `--review gemini` for a paid one; default is `QA_REVIEW` in `.env`, else off)
- **Thumbnail options (paid, about $0.034 each at 1K):** `uv run python -m engine thumbnail episodes/<slug>` draws text-free art per writer concept with `IMAGE_MODEL` (default `gemini-nano-banana-3`), typesets the exact overlay words in the `ThumbnailArt` composition, and writes `assets/thumbnail_a/b/c.png`; pick one and save it as `assets/thumbnail.png`. `--count`, `--check ollama:<model>` (stray-text check; default `QA_REVIEW`).
- **Redraw weak illustration beats (paid):** `uv run python -m engine art episodes/<slug> --beats b11,b58` writes text-free candidates to `assets/_art/`; `--apply` swaps them in (old files go to `assets/_replaced/`); `--size 1K|2K|4K`. Only `MediaOr3DHero` beats; clippings stay real source screenshots.
- **Viewer review (paid, about $0.50):** `uv run python -m engine watch episodes/<slug>` uploads a 720p copy plus the thumbnail, asks the external-critic rubric (niche and reference channels from the channel YAML `viewer_review` block, QA findings passed in as known), writes `07_viewer_review.md`, and deletes the upload. Model: `WATCH_MODEL`, else the writer model.
- **Record narration yourself (teleprompter, localhost page):** `uv run python -m engine record episodes/<slug>` (`--port 8765`, `--no-open`); then set `AUDIO_PROVIDER=recorded` + `S2S_PROVIDER=elevenlabs|none` in `.env` and re-voice with `--from audio`. See `docs/recording-studio.md`.
- **Producer video review notes (localhost player):** `uv run python -m engine review episodes/<slug>` (or a standalone `.mp4`; `--video`, `--out`, `--port 8770`, `--no-open`). Press `Space` to play/pause and `N` to add a categorized note at the current timestamp (auto-mapped to beat ID, visual component, and narration line); auto-saves to `08_producer_notes.md` (+ `.json`) and shuts down cleanly on **Save & Close**.
- **YouTube publish package (deterministic, $0):** `uv run python -m engine package episodes/<slug>` (`--out` optional) compiles `09_publish_package.md` directly from live `channels/<slug>.yaml` (`name`, `outro_line`), `main_props.json`, `03_script.md`, `01_dossier.json`, `assets/NOTES.md` (auto-extracting required CC-BY credits), `06_qa_report.md`, and `assets/thumbnail*.*`.
- **Channel brand assets (deterministic, $0):** `uv run python -m engine brand <channel_slug>` (`--out-dir`, `--colophon`, `--tagline` optional) reads `name`, optional `monogram` (derived from `name` if blank), `bookends.outro_line`, and `theme` from `channels/<channel_slug>.yaml` and renders `channels/<channel_slug>/brand/avatar.png` (`800×800`) and `banner.png` (`2560×1440`).
- **Before any render:** quit any video player showing `final/video_16x9.mp4` (MPC-BE: quit the app, not just the tab); the run stops early if the file is locked.

## Tools & Plugins
- **Blender MCP** for hero visuals (`media_or_3d_hero`); load the `blender-director` skill first.
- **Remotion plugin** skills for anything touching `renderer/`.
- **watch-video** plugin for QA of finished renders (keyframes + local transcript).
- **TubeAlfred** sends queries to an outside service: never pass it unpublished scripts, dossiers, or private data.
- **ffmpeg-llm** has broad access: review every command it proposes.

## Code Graph & Context Hygiene
- **Graphify code/docs graph:** Check `graphify-out/GRAPH_REPORT.md` or run `graphify query|path|affected` before broad greps; treat `EXTRACTED` edges as exact AST facts and `INFERRED` edges as cross-stack leads (Python ↔ TypeScript ↔ YAML ↔ docs) to verify in files. Git hooks auto-refresh AST on commit (`graphify update`, free); only re-run `graphify extract . --backend gemini --model gemini-3.5-flash-lite` (incremental, <$0.01, loading `GEMINI_API_KEY` from `.env` without printing it — never use Neon/Hydrogen) after meaningful edits to `docs/`, `channels/`, or Python↔TypeScript `data_payload` contracts.
- **Media inspection hygiene:** Delegate multi-image (`assets/`, `previews/`) and video inspection to a subagent (use `inherit` model for creative/editorial review, `flash` only for mechanical checks like stray text) so heavy media never stays in the main coding thread's context.
- **Timestamped video reviews:** When inspecting `08_producer_notes.md`, clip ±3s segments around flagged timestamps at full resolution instead of feeding an entire compressed render unless a holistic pacing watch is needed.
- **Rendered state & phase handoffs:** Read `episodes/<slug>/main_props.json` for rendered beat timings/payloads and `05_cues.json` for aligned SFX cues; use `/compact` or hand off via `docs/STATE.md` between review/planning and heavy edit/render phases.

## Non-Negotiable Invariants
1. **Live Grounded Research & Strict Per-Claim Provenance:** Pull macro series deterministically from FRED CSV and BLS Public API v1; compute deltas, CAGR, and rebased `start_year = 100` series in Python. Resolve Vertex grounding redirects to canonical publisher URLs. Every `MetricValue`, `ChartSeries`, `FactItem`, `MechanismNode`, and `Beat` carries its own `source_name`, `source_url`, and `dataset_or_date`. Never render a global/hardcoded episode `Source:` footer.
2. **Model Tiering & Resilience:** Route fast tasks to `LLM_FAST_MODEL` (`gemini-3.5-flash-lite`), scriptwriting to `LLM_WRITER_MODEL` (`gemini-4-neon` with `ThinkingConfig(thinking_level="medium")`, NO legacy `thinking_budget`, NO `temperature`/`top_p`/`top_k` overrides, 503/429 fallback to `LLM_WRITER_FALLBACK_MODEL`), and Stage 3 adversarial editorial review to `LLM_CRITIC_MODEL` (`gemini-4-hydrogen`).
3. **Strict 4-Field Metric Separation & Cue Isolation:** Separate numeric `value`, short `display_unit`, spaced `display_text`, natural `spoken_text`, and `axis_subtitle`. Every beat in `03_script.md` writes and parses strictly its own deduplicated `[CUE ...]` line(s). Every `data_chart` / `stat_callout` beat names its data with a `Data:` ref from the dossier data inventory (`engine/narrative/data_inventory.py`); the binder never falls back to another beat's numbers, and `validate_data_bindings` fails on missing/reused refs, unspoken stats, mismatched sources, and duplicate renders.
4. **Zero Global Slide Chrome & Print Editorial Craft:** `EditorialPaperCanvas` is a pure Warm Paper `#F4F1EA` surface with tactile paper grain (no global `MACRO SIGNAL` / `DATA BRIEF` header/footer bars). Render per-beat `EditorialSourceFootnote` only on `data_chart` and `editorial_clipping` beats. Use `nice()` rounded axis ticks, shared rebased axes with synchronized x-axis line cursors, collision-safe right-gutter callouts, and a clean 0.8s warm-paper visual settle at ending.
5. **Drop-In Media, `YOUR_TASKS.md`, & Audio Bed:** Keep `04_asset_briefs.md` intact AND auto-refresh `episodes/<slug>/YOUR_TASKS.md` (with automatic `[ ]` → `[x]` `assets/` scanning) on `storyboard`, `previews`, `render`, and `status`. `render_bridge.py` stages `assets/` files into `renderer/public/episode_assets/<slug>/`; `ensure_ambient_music_bed()` generates a cached warm editorial WAV mixed ~-24 dB under voice with 0.5s fade-in and 1.2s fade-out. Visual assets show only numbers from `01_dossier.json`, and never imitate a real publication's masthead or invent quotes/headlines attributed to real outlets.
6. **Hard QA Gates & Secrets:** `engine/narrative/linter.py` (`HardLintError`) enforces deterministic `PASS/FAIL` pre-flight hygiene (provenance, ungrounded thumbnail figures, spoken metadata/homophones, AI filler); Stage 3 (`validate-script`) then runs the adversarial `LLM_CRITIC_MODEL` gate (`SHIP`/`REVISE`/`SCRAP`, saved to `03_critic_report.md`; override with `--ignore-critic`, skipped under `--demo-llm`). Always inspect `previews/*.png` before `--stage render`. After render, `06_qa_report.md` lists repeated visuals/figures, cropped clippings, repeated narration, a long ending and (with a reviewer) frames that don't match the narration; it reports, never blocks. Never read, print, or commit `.env`.
7. **Narration Audio:** The voice comes from `AUDIO_PROVIDER` in `.env` and the channel YAML `audio` block; a chosen provider with a missing key fails loudly, never falls back. ElevenLabs model and voice settings are per channel (`elevenlabs_model` is the base; `elevenlabs_key_model` voices the opener, the last beat, and beats marked `Voice: key`; any other `Voice:` value is a model id for that beat). Voices without timestamps (Gemini TTS, local files) get measured word timings from `word_aligner.py`, and speech after the last script word is trimmed. Cached clips are reused, so only `--from audio` re-voices. The rest after each beat is planned by `engine/audio/pacing.py` at the audio stage (the script's `pause=` header is only a hint for the last beat), so changing rests never re-voices anything. With `audio.voice_by: passage` (channel YAML; default `beat`) consecutive beats of one chapter with the same voice settings are voiced as one take of up to `passage_max_chars`, and beat timing comes from its word timestamps (the take is never cut up; text voices only, never recorded takes). Visual cuts are then moved onto words by `engine/packaging/edit_cuts.py` at staging (picture only; a beat's cues stay on its own picture). The channel `bookends` hold silence for an intro sting (after the opening chapter, the hook beats, or at the start) and an end card (music only) and set the runtime floor, which the audio stage prints and post-render QA fails under. When the clip cleanup or alignment changes, bump the `edgefix` tag or `ALIGN_VERSION` in `engine/audio/timeline.py` (see `docs/audio-gemini-tts.md`).
8. **Docs & Domain-Agnostic Engine Guardrails:** Whenever CLI flags or defaults change, update the exact commands in `AGENTS.md` in the same change. Keep shared `engine/` code, prompts, and templates strictly channel- and topic-agnostic—never hardcode domain-specific examples (like auto insurance) into shared generators.
