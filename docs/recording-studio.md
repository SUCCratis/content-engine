# Recording studio: narrate an episode yourself

Record each beat in your own voice, get quick delivery notes after every take, then (optionally) convert the takes to a target voice with speech-to-speech before the normal audio stage. Code: `engine/studio/` (recorder, notes, paragraph split, coach) and `engine/audio/s2s.py` + `engine/audio/recorded_provider.py` (conversion and pipeline hook).

## Record
```powershell
uv run python -m engine record episodes/<slug>
```
This serves a page on `http://localhost:8765/` (next free port if busy; `--port`, `--no-open`) and opens it. Localhost is needed for microphone access. It reads beats from `04_storyboard.json`, or from `03_script.md` if there is no storyboard yet.

| Key | Action |
|---|---|
| Space | record / stop |
| R | retake (discards the waiting take and records again) |
| P | play back (the waiting take, else the kept one) |
| Enter | keep the take and move on |
| ← / → | previous / next beat |
| M | paragraph mode: off → 3 beats → 4 beats |
| N | AI coach on the current take (**paid Gemini call**; hidden without `GEMINI_API_KEY`) |

Takes are stored under `episodes/<slug>/audio/recorded/` (git-ignored):
- `<beat_id>.wav` is the kept take (48 kHz mono, 16-bit).
- `.pending/<beat_id>.wav` holds the latest unkept take.
- `.history/` holds older kept takes, which are never deleted automatically.
- `takes.json` records each take's hash, the script line's hash and its pace.

Everything comes from these files, so you can stop and resume another day. The page opens at the first beat you haven't kept. A beat whose script line changed after you kept it shows as amber ("stale"); record it again.

The browser records with echo cancellation, noise suppression and auto gain turned off. Set the mic level so the meter stays out of the red.

**Paragraph mode** records 3–4 beats in one take. Whisper finds where each beat's words fall, and the take is cut in the quietest moment between beats, padded by 120 ms. It needs `faster-whisper` (`uv sync --extra dev --extra align`). Listen to the split takes with P before you press Enter.

## Delivery notes
After each take you get at most two short lines, e.g. `Fast: 182 wpm (yours avg 150, beat 160) · Missed "annualized"`. They are computed locally and cost nothing, and they are about **delivery only, never accent**: speech-to-speech handles the accent.

| Note | How it's measured |
|---|---|
| Fast / Slow | Script words ÷ time from first to last word. Compared with your own average over kept takes once you have 3, otherwise with the beat's `target_seconds`. Flagged beyond ±15%. |
| Long pause after "x" | A gap of ≥0.65 s between words that isn't at punctuation. Without Whisper: any silence ≥0.9 s. |
| Monotone / Flat last sentence | Pitch is tracked by autocorrelation (70–350 Hz). Monotone means a standard deviation under 1.6 semitones over the take; flat ending means under 1.0 in the last third. |
| Energy fades | The last quarter of the speech is ≥6 dB quieter than the first half. |
| Clipping / Quiet | ≥0.05% of samples at full scale; peak below −24 dBFS. |
| Missed / Said "x" for "y" / Extra | The Whisper transcript is compared with the script; numbers are compared in spoken form. |
| Filler | Whisper is primed with "Umm, uh…" so it writes fillers out instead of dropping them, as it usually does. Voice outside any recognised word for ≥0.45 s is reported as a possible filler. |
| Noisy room / Mains hum | Noise floor (10th percentile of frame loudness) above −52 dBFS; a 50/60 Hz peak (with harmonics) ≥15 dB above the 30–400 Hz band in the quiet frames. |

The thresholds are heuristics in `engine/studio/notes.py` (`Thresholds`) and haven't been tuned on real takes yet. Without faster-whisper, the script, filler and word-pause checks are skipped.

**Coach (N):** sends the take and its script line to `LLM_COACH_MODEL`, which defaults to `LLM_FAST_MODEL`. It must be an audio-capable Gemini model. It returns at most two delivery notes. Each press is one paid call.

## Use the takes in the episode
Set in `.env`:
```
AUDIO_PROVIDER=recorded
S2S_PROVIDER=elevenlabs        # or: none (use your own recorded voice as-is)
ELEVENLABS_API_KEY=...         # required for elevenlabs
ELEVENLABS_S2S_VOICE_ID=...    # optional; default is the channel YAML audio.elevenlabs_voice_id
ELEVENLABS_S2S_MODEL=eleven_multilingual_sts_v2   # optional
ELEVENLABS_S2S_REMOVE_NOISE=false                 # optional
```
Then re-voice and render:
```powershell
uv run python -m engine run episodes/<slug> --from audio --to render --demo-llm --no-open
```
- `S2S_PROVIDER` is required with `AUDIO_PROVIDER=recorded`. A missing value or key fails loudly and never falls back.
- The audio stage stops before doing any work if any beat lacks a kept take, and lists those beats.
- Each take is converted with ElevenLabs Voice Changer (`POST /v1/voice-changer/{voice_id}`, checked against the API docs on 2026-12-10). Conversions are cached in `audio/converted/`, keyed by the take's SHA-256 plus the voice, model and settings. Re-recording one beat reconverts only that beat; nothing else is paid for again.
- The converted clip then goes down the normal `local_file` path, so Whisper alignment and the off-script tail trim work as for any recording. The beat cache key includes the take's hash, so a re-recorded beat is re-voiced.
- **Voice rights:** use a stock ElevenLabs voice or one you designed, never a clone of a real person. The default channel voice ID is a stock premade voice.

## Adding a local converter later
`S2S_PROVIDER=local` is reserved and raises "not implemented" for now. To add Seed-VC, RVC or similar:
1. Subclass `SpeechToSpeechConverter` in `engine/audio/s2s.py`.
2. Implement `cache_id()` (model, checkpoint, voice, settings) and `convert(take, out)`.
3. Return it from `get_s2s_converter` and accept the name in `check_s2s_settings`.

Caching, the recorded provider and alignment need no changes.
