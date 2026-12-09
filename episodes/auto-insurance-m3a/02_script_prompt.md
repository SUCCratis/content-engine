You are writing Chapter 1 (~90 seconds spoken, part of a 7-minute documentary) for "Macro Signal" (Follow the hidden money behind the headlines.).
Editorial lens: Investigative, data-first macroeconomics and corporate forensics. Explain complex housing, inflation, debt, labor, and business shifts through verifiable numbers, print-editorial visual comparisons, and sharp analytical takeaways.

=== CHANNEL ART DIRECTION (STRICTLY ENFORCE IN EVERY VisualDirection) ===
Channel: Macro Signal (`macro_signal`)
Preset: `print_editorial` | Background: `#F4F1EA` | Surface: `#EAE4D7` | Ink: `#1A1918` | Muted: `#6B665E` | Rule: `#CFC8B8` | Danger: `#C62E24` | Positive: `#1B6B46` | Warning: `#B87314` | Highlight: `#1D4ED8` | Fonts: `Newsreader` (serif), `DM Sans` (sans), `IBM Plex Mono` (mono) | Paper Grain: `True`
PRINT EDITORIAL VISUAL RULES (NON-NEGOTIABLE):
- Every visual direction and thumbnail MUST stay strictly inside Warm Paper (`#F4F1EA`) Print Editorial aesthetics (The Economist / FT / WSJ print magazine graphics, tactile newsprint/filing clippings on `#EAE4D7` paper, daylight/studio editorial photography on warm light tones, archival ink `#1A1918` drafting/cutaway illustrations with crimson `#C62E24`, ochre `#B87314`, and forest green `#1B6B46` accents).
- STRICTLY BAN dark slate backgrounds, black/dark moody backgrounds, glowing neon wireframes, glowing radar/webs, sparks, or cyberpunk/sci-fi lighting.

=== GROUNDED DOSSIER (USE ONLY THESE VERIFIED NUMBERS, ENTITIES & SOURCES) ===
Topic: Why US Auto Insurance Premiums Surged Since 2020
Verified Macro Series (FRED / BLS):
[
  {
    "id": "s_primary",
    "title": "Motor Vehicle Insurance CPI",
    "series_id": "CUSR0000SETE",
    "labels": [
      "2019",
      "2020",
      "2021",
      "2022",
      "2023",
      "2024",
      "2025",
      "2026"
    ],
    "values": [
      100.0,
      95.4,
      99.0,
      106.8,
      125.4,
      147.7,
      156.3,
      152.6
    ],
    "total_pct_change": 52.6,
    "cagr_pct": 6.22,
    "source_name": "U.S. Bureau of Labor Statistics (BLS) & Federal Reserve Economic Data (FRED)",
    "source_url": "https://data.bls.gov/timeseries/CUSR0000SETE",
    "dataset_or_date": "BLS CUSR0000SETE (2019-01 to 2026-10); FRED CUSR0000SETD (2019-01-01 to 2026-10-01)"
  },
  {
    "id": "s_comparison",
    "title": "Cumulative Change (2019\u20132026)",
    "series_id": "CUSR0000SETE,CUSR0000SETD,CUSR0000SETA02,CPIAUCSL",
    "labels": [
      "Used Cars & Trucks CPI",
      "Overall Consumer Price Index (CPI)",
      "Motor Vehicle Insurance CPI",
      "Motor Vehicle Maintenance & Repair CPI"
    ],
    "values": [
      29.1,
      30.0,
      52.6,
      54.0
    ],
    "total_pct_change": null,
    "cagr_pct": null,
    "source_name": "U.S. Bureau of Labor Statistics & FRED (Python computed)",
    "source_url": "https://data.bls.gov/timeseries/CUSR0000SETE",
    "dataset_or_date": "BLS CUSR0000SETE (2019-01 to 2026-10); FRED CUSR0000SETD (2019-01-01 to 2026-10-01); FRED CUSR0000SETA02 (2019-01-01 to 2026-10-01); FRED CPIAUCSL (2019-01-01 to 2026-10-01)"
  },
  {
    "id": "bls_cusr0000sete",
    "title": "Motor Vehicle Insurance CPI",
    "series_id": "CUSR0000SETE",
    "labels": [
      "2019",
      "2020",
      "2021",
      "2022",
      "2023",
      "2024",
      "2025",
      "2026"
    ],
    "values": [
      571.05,
      544.62,
      565.36,
      609.95,
      716.17,
      843.21,
      892.47,
      871.33
    ],
    "total_pct_change": 52.6,
    "cagr_pct": 6.22,
    "source_name": "U.S. Bureau of Labor Statistics (BLS)",
    "source_url": "https://data.bls.gov/timeseries/CUSR0000SETE",
    "dataset_or_date": "BLS CUSR0000SETE (2019-01 to 2026-10)"
  },
  {
    "id": "fred_cusr0000setd",
    "title": "Motor Vehicle Maintenance & Repair CPI",
    "series_id": "CUSR0000SETD",
    "labels": [
      "2019",
      "2020",
      "2021",
      "2022",
      "2023",
      "2024",
      "2025",
      "2026"
    ],
    "values": [
      296.0,
      305.99,
      317.94,
      344.14,
      383.83,
      407.27,
      431.44,
      455.77
    ],
    "total_pct_change": 54.0,
    "cagr_pct": 6.36,
    "source_name": "Federal Reserve Economic Data (FRED)",
    "source_url": "https://fred.stlouisfed.org/series/CUSR0000SETD",
    "dataset_or_date": "FRED CUSR0000SETD (2019-01-01 to 2026-10-01)"
  },
  {
    "id": "fred_cusr0000seta02",
    "title": "Used Cars & Trucks CPI",
    "series_id": "CUSR0000SETA02",
    "labels": [
      "2019",
      "2020",
      "2021",
      "2022",
      "2023",
      "2024",
      "2025",
      "2026"
    ],
    "values": [
      139.77,
      144.29,
      182.52,
      205.89,
      191.18,
      179.9,
      184.95,
      180.45
    ],
    "total_pct_change": 29.1,
    "cagr_pct": 3.72,
    "source_name": "Federal Reserve Economic Data (FRED)",
    "source_url": "https://fred.stlouisfed.org/series/CUSR0000SETA02",
    "dataset_or_date": "FRED CUSR0000SETA02 (2019-01-01 to 2026-10-01)"
  },
  {
    "id": "fred_cpiaucsl",
    "title": "Overall Consumer Price Index (CPI)",
    "series_id": "CPIAUCSL",
    "labels": [
      "2019",
      "2020",
      "2021",
      "2022",
      "2023",
      "2024",
      "2025",
      "2026"
    ],
    "values": [
      255.65,
      258.86,
      270.97,
      292.63,
      304.7,
      313.7,
      321.96,
      332.4
    ],
    "total_pct_change": 30.0,
    "cagr_pct": 3.82,
    "source_name": "Federal Reserve Economic Data (FRED)",
    "source_url": "https://fred.stlouisfed.org/series/CPIAUCSL",
    "dataset_or_date": "FRED CPIAUCSL (2019-01-01 to 2026-10-01)"
  }
]

Verified Causal Mechanisms (with per-claim provenance):
[
  {
    "id": "mech_1",
    "title": "Commercial Auto Underwriting Losses",
    "summary": "U.S. commercial auto insurers posted severe underwriting losses driven by structural distress in the P&C sector.",
    "named_entities": [
      "AM Best",
      "U.S. commercial auto insurers"
    ],
    "key_stat": "$4.9 billion in underwriting losses in 2024",
    "source_name": "Risk & Insurance",
    "source_url": "https://riskandinsurance.com/commercial-auto-underwriting-results-show-signs-of-long-awaited-improvement-am-best/",
    "dataset_or_date": "2024"
  },
  {
    "id": "mech_2",
    "title": "Total Loss Frequency Peak",
    "summary": "Vehicle total loss frequency reached record levels due to repair complexities, aluminum panels, and specialized bonding agents.",
    "named_entities": [
      "CCC Intelligent Solutions"
    ],
    "key_stat": "23.1% total loss frequency",
    "source_name": "CCC Intelligent Solutions",
    "source_url": "https://ir.cccis.com/news-releases/news-release-details/ccc-crash-course-2026-report-finds-higher-severity-and-record",
    "dataset_or_date": "2026"
  },
  {
    "id": "mech_3",
    "title": "Social Inflation and Excess Losses",
    "summary": "Auto and general liability insurers absorbed billions in excess losses driven by litigation trends and third-party litigation funding.",
    "named_entities": [
      "Triple-I",
      "U.S. auto and general liability insurers"
    ],
    "key_stat": "$274.8 billion to $337 billion in excess losses",
    "source_name": "Insurance Information Institute",
    "source_url": "https://www.iii.org/blog/rising-litigation-adds-pressure-to-auto-liability-costs",
    "dataset_or_date": "2016 through 2025"
  }
]

Cited Industry / News Sources:
[
  {
    "id": "src_1",
    "title": "Commercial Auto Underwriting Results Show Signs of Long-Awaited Improvement: AM Best",
    "publisher": "Risk & Insurance",
    "url": "https://riskandinsurance.com/commercial-auto-underwriting-results-show-signs-of-long-awaited-improvement-am-best/",
    "date": "2025-2026",
    "key_findings": [
      "Commercial auto insurers posted $4.9 billion in underwriting losses in 2024."
    ]
  },
  {
    "id": "src_2",
    "title": "CCC Crash Course Report Finds Higher Severity and Record",
    "publisher": "CCC Intelligent Solutions",
    "url": "https://ir.cccis.com/news-releases/news-release-details/ccc-crash-course-2026-report-finds-higher-severity-and-record",
    "date": "2026",
    "key_findings": [
      "Total loss frequency reached a historic high of 23.1%."
    ]
  },
  {
    "id": "src_3",
    "title": "Rising Litigation Adds Pressure to Auto Liability Costs",
    "publisher": "Insurance Information Institute",
    "url": "https://www.iii.org/blog/rising-litigation-adds-pressure-to-auto-liability-costs",
    "date": "2026",
    "key_findings": [
      "Excess losses and related expenses from 2016 through 2025 reached up to $337 billion."
    ]
  },
  {
    "id": "src_4",
    "title": "US Commercial Auto Insurers Struggle as Losses Top 10 Billion",
    "publisher": "Captive.com",
    "url": "https://www.captive.com/news/us-commercial-auto-insurers-struggle-as-losses-top-10-billion",
    "date": "2025",
    "key_findings": [
      "Cumulative losses topped $10 billion over a short multi-year stretch."
    ]
  }
]

Verified Facts:
[
  {
    "id": "f_cusr0000sete",
    "claim": "Motor Vehicle Insurance CPI rose +52.6% from 2019 to 2026 (+6.2% CAGR)",
    "value": "+52.6%",
    "unit": "%",
    "source_name": "U.S. Bureau of Labor Statistics (BLS)",
    "source_url": "https://data.bls.gov/timeseries/CUSR0000SETE",
    "dataset_or_date": "BLS CUSR0000SETE (2019-01 to 2026-10)",
    "verified_by_code": true
  },
  {
    "id": "f_cusr0000setd",
    "claim": "Motor Vehicle Maintenance & Repair CPI rose +54.0% from 2019 to 2026 (+6.4% CAGR)",
    "value": "+54.0%",
    "unit": "%",
    "source_name": "Federal Reserve Economic Data (FRED)",
    "source_url": "https://fred.stlouisfed.org/series/CUSR0000SETD",
    "dataset_or_date": "FRED CUSR0000SETD (2019-01-01 to 2026-10-01)",
    "verified_by_code": true
  },
  {
    "id": "f_cusr0000seta02",
    "claim": "Used Cars & Trucks CPI rose +29.1% from 2019 to 2026 (+3.7% CAGR)",
    "value": "+29.1%",
    "unit": "%",
    "source_name": "Federal Reserve Economic Data (FRED)",
    "source_url": "https://fred.stlouisfed.org/series/CUSR0000SETA02",
    "dataset_or_date": "FRED CUSR0000SETA02 (2019-01-01 to 2026-10-01)",
    "verified_by_code": true
  },
  {
    "id": "f_cpiaucsl",
    "claim": "Overall Consumer Price Index (CPI) rose +30.0% from 2019 to 2026 (+3.8% CAGR)",
    "value": "+30.0%",
    "unit": "%",
    "source_name": "Federal Reserve Economic Data (FRED)",
    "source_url": "https://fred.stlouisfed.org/series/CPIAUCSL",
    "dataset_or_date": "FRED CPIAUCSL (2019-01-01 to 2026-10-01)",
    "verified_by_code": true
  },
  {
    "id": "fact_1",
    "claim": "Auto insurance rates climbed on average between February 2020 and late 2025/2026.",
    "value": "55",
    "unit": "percent",
    "source_name": "Risk & Insurance",
    "source_url": "https://riskandinsurance.com/commercial-auto-underwriting-results-show-signs-of-long-awaited-improvement-am-best/",
    "dataset_or_date": "February 2020 to late 2025/2026",
    "verified_by_code": false
  },
  {
    "id": "fact_2",
    "claim": "Record-setting annualized spikes hit in April 2024.",
    "value": "22.6",
    "unit": "percent",
    "source_name": "Captive.com",
    "source_url": "https://www.captive.com/news/us-commercial-auto-insurers-struggle-as-losses-top-10-billion",
    "dataset_or_date": "April 2024",
    "verified_by_code": false
  },
  {
    "id": "fact_3",
    "claim": "Personal auto premiums were raised in 2023.",
    "value": "14.4",
    "unit": "percent",
    "source_name": "Risk & Insurance",
    "source_url": "https://riskandinsurance.com/commercial-auto-underwriting-results-show-signs-of-long-awaited-improvement-am-best/",
    "dataset_or_date": "2023",
    "verified_by_code": false
  },
  {
    "id": "fact_4",
    "claim": "Personal auto premiums were raised in 2024.",
    "value": "12.8",
    "unit": "percent",
    "source_name": "Risk & Insurance",
    "source_url": "https://riskandinsurance.com/commercial-auto-underwriting-results-show-signs-of-long-awaited-improvement-am-best/",
    "dataset_or_date": "2024",
    "verified_by_code": false
  },
  {
    "id": "fact_5",
    "claim": "The average loss per commercial auto claim escalated in 2025.",
    "value": "31537",
    "unit": "USD",
    "source_name": "Risk & Insurance",
    "source_url": "https://riskandinsurance.com/commercial-auto-underwriting-results-show-signs-of-long-awaited-improvement-am-best/",
    "dataset_or_date": "2025",
    "verified_by_code": false
  }
]

ACTIVE CHAPTER ASSIGNMENT (WRITE ONLY THIS CHAPTER):
- Chapter 1: The 52.6% Shock (~90s)
  Key Question: Why did U.S. motor vehicle insurance climb 52.6% from 2019 to 2026 while broader inflation cooled?
  Assigned Scope / Mechanisms: Motor Vehicle Insurance CPI 6.2% annual compound surge vs. overall CPI

RESERVED FOR LATER CHAPTERS (TEASE ONLY — DO NOT SPOIL THEIR SPECIFIC STATS, CARRIER RATIOS, OR PUNCHLINES IN THIS CHAPTER):
- Chapter 2: Totaled by Design (~85s) — How did minor fender-benders turn into record-high total loss claims? [RESERVED: Total Loss Frequency Peak (CCC Intelligent Solutions); Aluminum panels, specialized bonding agents, and embedded sensor repair complexity]
- Chapter 3: The Commercial Bleed (~85s) — Why are commercial auto insurers posting structural underwriting losses even after raising rates? [RESERVED: Commercial Auto Underwriting Losses (AM Best); Structural distress across the P&C insurance sector]
- Chapter 4: Social Inflation and the Legal Bill (~90s) — How are courtroom trends and third-party litigation funding inflating every driver's policy? [RESERVED: Social Inflation and Excess Losses (Triple-I); Third-party litigation funding and nuclear verdict spillover]
- Chapter 5: The New Floor for Premiums (~70s) — If car prices stabilize, why won't insurance premiums return to 2019 levels? [RESERVED: Permanent reset in repair complexity, underwriting loss recovery, and litigation risk]

=== NON-NEGOTIABLE DOCUMENTARY WRITING RULES ===
1. CONCRETE OPENING HOOK (Sentence 1): Open immediately with concrete human or dollar stakes (a real driver, a real renewal bill, a named insurer, or a real state). NEVER use abstract AI throat-clearing: "household ledgers", "macroeconomic baselines", "shifted dramatically upward", "sharp shock", "stark trajectory", "cost structure fractured", "unprecedented pace", "welcome back", "let's dive in".
2. STRICT CHAPTER SCOPE (NO SPOILERS FOR CHAPTERS 2–5): Stay strictly inside Chapter 1's assigned arc (The 52.6% Shock). Do NOT dump stats, carrier combined ratios, or underwriting turnarounds reserved for later chapters inside Chapter 1! In your closing bridge beat, TEASE the upcoming chapters' questions without giving away their numbers or punchlines.
3. STRICT PER-BEAT PROVENANCE: Every single beat MUST cite its OWN exact `Source:`, `SourceURL:`, and `DatasetOrDate:` from the dossier above. NEVER attribute an AAA/CCC repair study or insurer underwriting loss to the Bureau of Labor Statistics!
4. PLAIN-ENGLISH JARGON TRANSLATION: Whenever you introduce a technical finance, insurance, or macro term (such as "combined ratio", "underwriting loss", "CAGR", "loss severity", or "reinsurance"), immediately translate it into plain English in one short phrase on first use (e.g., "a 103 percent combined ratio—meaning it paid out a dollar and three cents for every dollar collected").
5. EXPLICIT TIME CUES ON YEAR SHIFTS: Keep chronology crystal clear. Whenever narration shifts backward or forward in time (e.g., jumping from 2024 data back to 2023 figures, or from 2020 to 2026), state the explicit year aloud in that sentence ("Back in 2023...", "By early 2024...") so listeners never lose track of the timeline.
6. BREATHING ROOM & STAT DENSITY (NO MACHINE-GUN NUMBERS): Aim for at most ONE key statistic per beat, and include 2 to 3 narrative/explanatory beats with ZERO new statistics so major figures have room to land. Never stack 15+ figures into 75–90 seconds.
7. SPOKEN-FIRST ENGLISH FOR TTS:
   - Write natural spoken English. NEVER include `=`, parentheses `()`, base-period strings like `1982-84`, or `"jump of plus X%"`.
   - Spell out single-digit counts before nouns ("four ultrasonic sensors", "two states", "three carriers") so TTS never blurs "4" with "for" or "2" with "to".
   - Mix crisp 4-8 word punchy sentences with 14-22 word analytical sentences for human rhythm.
8. SHOTLIST PACING (4 to 7 seconds per beat, ~10 to 12 beats for Chapter 1):
   - Alternate cleanly across these 4 shot types (`shot=`):
     - `data_chart` (verified FRED/BLS time-series or comparison bars)
     - `stat_callout` (brief kinetic single-figure punch)
     - `editorial_clipping` (real article, rate filing, or study excerpt placed in `assets/`)
     - `media_or_3d_hero` (1-2 signature beats for a real photo, editorial illustration, or Blender 3D clip)
   - Every `VisualDirection:` MUST strictly match the Channel Art Direction above.
   - Emit ONLY 1 `[CUE ...]` line per beat referencing an exact verbatim phrase from THAT beat's narration (never repeat cues from other beats).

=== REQUIRED OUTPUT FORMAT (PURE MARKDOWN, NO OUTER CODE FENCES) ===
Output ONLY clean Markdown following this exact structure:

# <Punchy Documentary Title>

## Beat: b01_hook | shot=media_or_3d_hero | act=hook | pause=350ms | duration=6s
Chapter: Chapter 1 — <Short Chapter Name>
Headline: <Short Editorial Headline>
Source: <Exact Source Name from Dossier>
SourceURL: <Exact URL from Dossier>
DatasetOrDate: <Exact Dataset or Date>
VisualDirection: <Concrete 1-sentence direction strictly honoring the Channel Art Direction above>

<Spoken narration paragraph for this 4-7 second beat.>

[CUE stage=1 action=reveal sfx=impact]: <exact verbatim phrase from this beat's narration>

## Beat: b02_... | shot=data_chart | act=act1 | pause=450ms | duration=7s
...
