# Review todo: Gemini Neon critique of the 8:17 render (2026-12-12)

Gemini's verdict: **REVISE**. Hook PASS, Writing FAIL, Visuals FAIL, YPP risk PASS. It picked **thumbnail A** over C.
Nothing below has been done yet. I checked each point against the files; "Checked" says what I found.

## Status after the producer's decisions (2026-12-12)
Decisions: C2 keep and explain; D1 redraw; B7 crop the stamp out; re-voice batch OK; D2 keep own voice, vary pauses, 4 more key lines. Not committed.
- A1-A3: stat cards show the previous figure only; each row has its own source and a label without its figure (`render_bridge.ledger_row_label/_source`, `StatCallout.tsx`).
- A4, B1, B2, C5: `custom/` scenes fixed (blocks drop in from above; line waits then lowers onto the stack; gauge rises with the drain, dashed line removed; calendar instead of gavel).
- B3: b24 clipping re-cut to start at "While underwriting results improved in 2025" (`assets/b21_loss_severity.png`; old in `_replaced/`). B4: footers dedupe source names, multi-dataset charts show names only (`chartUtils.ts`). B5: marker takes the primary line colour. **Not done: re-basing 4:01 to 2022 = 100** (those figures are not in the dossier, and on-screen numbers must come from it).
- B6, C1, C2, C3, C4: script lines changed, 6 re-voiced. b48 headline now "$4.9 Billion in Commercial Underwriting Losses" (ledger label).
- B7: stamp removed and car shifted right in `assets/thumbnail_a.png` (old: `_replaced/thumbnail_a_with_stamp.png`). `thumbnail_a_badge.png` and `thumbnail.png` untouched.
- D1: b25 redrawn (generic sedan, no roof pods); old file in `_replaced/`.
- D2: pauses planned per beat (`engine/audio/pacing.py`: 800 ms chapter turns, ~620 after stat cards and key beats, ~560 after a question, 200 inside a thought, ~320 +/- 50 otherwise); b22, b40, b61, b66 now `Voice: key` (400 characters). Total 8:21.

---

Cost key: **free** = code/asset edits plus a free re-render · **voice** = ElevenLabs re-voice of the lines named · **$** = paid image call.

---

## A. Bugs I introduced last round (engine code, fixes every future episode)

- [x] **A1. Running-list stat cards credit the wrong source.** Example: at 5:14 the header reads "U.S. Bureau of Labor Statistics · April 2024" above rows from Risk & Insurance and Triple-I. Same problem at 1:30 (FRED +54.0% under a CCC header), 4:41, 4:58 and 5:30.
  - Checked: yes. The list shows the newest card's source above every row.
  - Fix: give each row its own small source tag and drop the shared header. Free.
- [x] **A2. A row label repeats its own number.** "Average Commercial Claim Hits $31,537 … $31,537" (6:42) and "Annualized Spikes Hit 22.6% in April 2024 … 22.6%" (5:14).
  - Checked: yes. Row labels reuse the card headlines, which contain the figure.
  - Fix: strip figures from row labels ("Average commercial claim", "April 2024 12-month peak"). Free.
- [x] **A3. Four running-list cards in 50 seconds (4:41–5:39) still feel like a template.**
  - Checked: partly. The list grows each time, but four in a row is too many.
  - Fix: only the first card of a run shows the full list; later cards show just their own figure plus the one before. Or see B5. Free.
- [x] **A4. "Sensors & calibration" slides up through the lower blocks (2:52).**
  - Checked: yes. The top block enters from below, so for a moment it sits over the lower blocks.
  - Fix: drop it in from above onto the stack. Free.

## B. Episode fixes (free)

- [x] **B1. Closing scene (8:01–8:07): the "Renewal price" line falls through the blocks as they slide in.**
  - Checked: yes. The line moves down while the blocks enter from the left across it.
  - Fix: stack the three blocks first, then lower the line to rest on top of them. Free.
- [x] **B2. Shared-capital scene (7:11–7:14): a dashed line points at nothing, and "Personal auto prices" snaps up.**
  - Checked: likely. The price bar is spring-driven, so it jumps.
  - Fix: ease the rise in step with the tank draining; label the dashed line as the minimum cushion, or remove it. Free.
- [x] **B3. Clipping at 3:04 starts mid-sentence** ("affordability pressures, claim-filing behavior…").
  - Checked: yes. My re-cut pulled in two lines of context, and the first starts mid-sentence.
  - Fix: start at "While underwriting results improved in 2025…". Free.
- [x] **B4. Source footers.**
  - Checked: yes. 0:08 and 4:01 say "…(FRED); Federal Reserve Economic Data (FRED)", and 2:07 lists only the insurance series ID for a four-index chart.
  - Fix: remove duplicate source names in the footer formatter (engine) and give the bar chart a plain BLS & FRED footer. Free.
- [x] **B5. 4:01 chart.**
  - Checked: partly. It isn't a copy of 0:08: it's zoomed from 2022, while 0:08 runs 2019–2026. Its gold "2022: 106.8" tag sits on the insurance value but is coloured like the CPI line, which is a real styling bug.
  - Fix: colour the marker to match its line (engine, free). For a clearer difference from 0:08, re-base it to 2022 = 100, which needs a new chart option.
- [x] **B6. 0:17: the "Pressure One" headline appears while the narrator is still on "Three structural pressures…".**
  - Checked: yes. That sentence opens beat b03.
  - Fix: move "Three structural pressures locked in that gap." to the end of b02 so b03 starts on "First…". That changes which clip carries which words, so it needs a re-voice of b02 and b03 (voice, ~200 characters).
- [x] **B7. Thumbnail A.** Gemini says remove the red starburst stamp on the wheel arch and give "FOR THIS?" more room.
  - Fix: shift the art 40–60 px right (free). The stamp is part of the drawn art, so removing it means cropping it out (free, might lose part of the car) or redrawing the art ($, ~$0.03).

## C. Script and fact framing (needs voice)

- [x] **C1. 3:32 → 3:41 scope jump.** The clipping highlights $143.6B–$173.1B (auto liability, 2015–2024); the stat card then says $274.8B–$337B, which Triple-I covers for **auto and general liability** (dossier confirms).
  - Fix: b29 narration becomes "…across auto and general liability combined, excess losses hit $274.8 billion to $337 billion." Voice, 1 line.
- [x] **C2. 5:30's "55%" vs the opening "52.6%".** Different source (Risk & Insurance, average rates from February 2020) and different measure (BLS CPI since 2019). Viewers may think one is wrong.
  - Fix: either say "Measured from February 2020, Risk & Insurance puts the average rate climb at 55 percent" (voice, 1 line), or cut b42 and let the BLS series carry the story. **Your call.**
- [x] **C3. "Liability bills" at 4:01 while the chart shows the overall insurance price index.** Fix: say "auto insurance premiums didn't follow." Voice, 1 line.
- [x] **C4. Chapter-bridge questions all use one template** (3:19, 5:46, 7:44).
  - Fix: rewrite 3:19 and 5:46 as direct statements; keep 7:44, which the ending answers. Voice, 2 lines.
- [x] **C5. 4:24 courtroom scene shows a gavel while the narration says "even when cases settle before trial".**
  - Fix: swap the gavel for a calendar/timeline (free), or reword the line (voice). Minor.

## D. Paid or bigger decisions (your call)

- [x] **D1. 3:11 illustration:** the main car looks like a Tesla Model Y, and background cars have self-driving roof sensors. I noticed the resemblance and let it through. Fix: redraw without brand look-alikes or roof pods ($, ~$0.03).
- [x] **D2. Voice is "flat synthetic TTS".** It's your ElevenLabs clone, and Gemini says to use a human narrator.
  - Options: record it yourself with `engine record` (free, your time); try a different ElevenLabs model or settings (voice, whole episode, ~6,600 characters); or keep it.
  - Not something I can fix in code. Biggest single lever on the "Writing" FAIL.

## Not doing / disagree

- **"Consolidate 14.4%, 12.8% and 22.6% into one bar chart."** These are different measures (yearly rises vs a 12-month peak). One bar chart would set them side by side as if comparable. A3 plus the source tags in A1 fixes the template feel without that.

---

### Suggested batch if you say go
A1–A4, B1–B5 and B7 (shift only) are free. Then C1, C3, C4 and B6 as one re-voice (~6 lines, ~600 characters). C2, D1 and D2 wait for your decision. One free render at the end, then frame checks at every changed spot.

---

### Round 2 (12-12, second viewer review of the 8:21 cut, thumbnails A and C)
Reviews: `07_viewer_review_thumb_a.md`, `07_viewer_review_thumb_c.md` (Click & Hook PASS for both; both thumbnails kept for a later test).
- [x] **3:33 clipping (b28)** began mid-sentence ("That figure is ...") and showed $143.6B-$173.1B that the narration never says. Re-cut from the article's opening paragraph (repair and medical costs, then litigation), re-flowed into 4 larger lines. No figures. Old file in `assets/_replaced/`; script `.scratch/visuals/assets/b28_v3_crop.py`.
- [x] **2:47 scissors (b22):** the reviewer said the total-loss line stays frozen. Frames show it already sinks with the car's value. The real flaw was that the first two blocks reached the line before the third landed. Blocks resized so only the third crosses, and the bill stays under the car's value; the line now runs behind the blocks so it no longer strikes through the "Sensors & calibration" label.
- [ ] Not acted on (reviewer leads, checked): "~1 s dead air between every beat". Measured heard gaps are 0.20-0.97 s, median 0.48 s. The remaining pacing note is the one-sentence-per-beat cut rhythm, a script/structure change.
- [ ] Open from the review, needs your call: fewer clipping cards (20+), cut the b42 "55% since Feb 2020" card, b37 "one policy, two squeezes" using the combined $337B, blueprint labels at 0:54 too small on mobile.

---

### Round 3 (12-13, viewer review of the passage-voiced 8:21 cut, thumbnails A and C: `07_viewer_review_r3_thumb_a/c.md`)
Both REVISE. Click & Hook PASS for both; Visual Execution FAIL with A, PASS with C. Checked each lead before acting:
- [x] **3:11 "kept climbing through 2026"**: true error (dossier index peaks 2025 at 156.3, 152.6 in 2026). Now "stayed near its 2025 record through 2026"; one passage re-voiced (450 characters).
- [x] **4:55 card**: the combined auto + general $337B sat under "one policy, two squeezes", and 23.1% was repeated. Redrawn with no figures ("Costlier to fix" / "Harder to predict", "both priced into the premium"). Free.
- [x] **0:58 "exhale"**: the narration is silent there; it was the paper-slide sound on the intro sting. Removed.
- [x] **4:53 text glitch**: not in the master (90 frames checked); small red text shimmering in the 720p upload. Header enlarged.
- [x] **End card "dead air"**: 12.8 s cut to 6 s (YouTube end screens need at least 5 s).
- [x] **Clipping cards**: `Visual: hold` (new) on b13, b24, b45, b64, b66: the previous picture stays up, so 24 cards become 19 and the CCC "higher severity" quote shows once.
- [x] **6:30 illustration (b51)**: arrows pointed every way. Brief rewritten (truck and sedan on platform scales, no arrows or text) and redrawn (~$0.03); old art in `assets/_replaced/`.
- [ ] Not acted on: move the intro to 0:18 (one reviewer); collapse the four rate-hike cards into one chart; add a cross-subsidy caveat at 7:07; cut the 23.1% repeats in narration (script changes, paid re-voice).

---

### Before the first upload (producer, 12-13)
- [x] Thumbnail: **C** ("THE HIDDEN BILL") saved as `assets/thumbnail.png`.
- [ ] **Brainstorm channel setup and posting strategy** before uploading anything: channel name/handle, banner and avatar, About text, upload cadence, first-video title and description, chapters, pinned comment, end screen, playlists, Shorts plan.
- [ ] Other pre-launch items the producer wants to cover in that session (to collect then).
- [ ] Upload (producer does it; the engine never uploads).
