# Producer Tasks — The Hidden Bill Behind Your Car Insurance Renewal
- **Episode:** `episodes/auto-insurance-m3a/`
- **Status:** 0/5 beat assets ready | Thumbnail: missing
- **Already automated by Remotion:** 7 chart/stat beats (no action needed).

## 1. Screenshots / Clippings (`editorial_clipping`)

- [ ] **`assets/b04_gap_meaning.png`** (~12s)
  - **What to capture:** Layered tactile print clippings showing cropped CPI category tables in dark ink, with ochre highlighter bar across the motor vehicle insurance line.
  - **Highlight:** `inflation wave never broke`
  - **Source:** [U.S. Bureau of Labor Statistics & FRED](https://data.bls.gov/timeseries/CUSR0000SETE)

- [ ] **`assets/b07_april_2024_peak.png`** (~10s)
  - **What to capture:** Close-up newsprint clipping on warm paper with headline and a red editorial margin bracket calling out 22.6% annualized rate spikes in April 2024.
  - **Highlight:** `record 22.6 percent`
  - **Source:** [Captive.com](https://www.captive.com/news/us-commercial-auto-insurers-struggle-as-losses-top-10-billion)

- [ ] **`assets/b11_greedy_myth.png`** (~10s)
  - **What to capture:** Tactile collage of state insurance rate-filing covers and printed policy declarations arranged on desk paper.
  - **Highlight:** `simple corporate greed`
  - **Source:** [Risk & Insurance](https://riskandinsurance.com/commercial-auto-underwriting-results-show-signs-of-long-awaited-improvement-am-best/)

## 2. Blender / Hero Visuals (`media_or_3d_hero`)

- [ ] **`assets/b01_hook.mp4`** (or `.png` / `.mov` / `.webm`)
  - **Export specs:** `1920x1080 | 30fps | ~12s | muted`
  - **Shot:** Daylight overhead editorial photograph showing a paper auto insurance renewal bill beside car keys, with subtle newsprint grain and a crimson ink underline circling the new monthly total.
  - **Plays over line:** "You have no speeding tickets, no fender-benders, and the exact same car sitting in your driveway. Yet you tear open your six-month insurance renewal, and the bill is hundreds of dollars higher."

- [ ] **`assets/b12_bridge.mp4`** (or `.png` / `.mov` / `.webm`)
  - **Export specs:** `1920x1080 | 30fps | ~13s | muted`
  - **Shot:** Ink cutaway editorial illustration on warm paper divided into three clean vertical panels by thin divider rules: a damaged car bumper accented in ochre, a red-ink insurer ledger, and a courtroom gavel in blue.
  - **Plays over line:** "But follow the money behind that renewal bill, and three hidden forces emerge: cars built to total, insurers bleeding cash, and a rising courtroom tab landing right in your driveway."

## 3. Thumbnail (Pick 1, save as `assets/thumbnail.png` at `1280x720`)

| Option | Text (2–4 words) | Visual |
| --- | --- | --- |
| Concept 1 | `TOTALED FOR THIS?` | Overhead studio editorial photograph on a paper backdrop of a single slightly dented modern car bumper corner resting beside a heavy crimson rubber stamp reading 'TOTAL LOSS' on a tactile manila claim folder, crisp daylight shadows, ink callout lines. |
| Concept 2 | `THE 52.6% TRAP` | Tactile print-editorial collage on textured warm newsprint featuring an ink technical cutaway of a sedan front bumper packed with micro-sensors and aluminum-panel callouts, layered over a torn renewal bill with a bold crimson underline. |
| Concept 3 | `WHO PAYS THIS?` | Minimalist Economist-style editorial illustration on warm paper of a classic brass balance scale where a small ink-drawn sedan on the left is outweighed by a towering stack of legal briefs bound in crimson ribbon on the right. |

## 4. Style Cheatsheet
- **Palette:** Warm Paper `#F4F1EA` | Card `#EAE4D7` | Ink `#1A1918` | Accent Red `#C62E24` | Ochre `#B87314` | Green `#1B6B46`
- **Look & Fonts:** Newsreader / DM Sans / IBM Plex Mono — daylight print-editorial look, tactile paper/card framing, no dark neon.

## 5. What to Run Next
_The voice comes from `AUDIO_PROVIDER` in `.env`; these commands don't override it._

- **After adding assets** (reuses the existing narration, no TTS calls):
  ```powershell
  uv run python -m engine run episodes/auto-insurance-m3a --from previews --to render --demo-llm --no-open
  ```
- **Only after changing the script, voice or audio provider** (re-voices changed beats):
  ```powershell
  uv run python -m engine run episodes/auto-insurance-m3a --from audio --to render --demo-llm --no-open
  ```
- Quit any video player showing `final/video_16x9.mp4` first; the run stops if the file is locked.
