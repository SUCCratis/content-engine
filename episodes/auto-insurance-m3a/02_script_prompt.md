You are writing Chapter 1 (~45 seconds spoken (6–8 tight beats, ~105–125 spoken words total; deliver hook + core macro divergence ONCE and enter Mechanism #1 before 0:50), part of a 7-minute documentary) for "Macro Signal" (Follow the hidden money behind the headlines.).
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
    "claim": "Motor vehicle insurance CPI rose 22.6% over 12 months to April 2024, the peak of the surge.",
    "value": "22.6",
    "unit": "percent",
    "source_name": "U.S. Bureau of Labor Statistics (BLS)",
    "source_url": "https://data.bls.gov/timeseries/CUUR0000SETE",
    "dataset_or_date": "CPI-U motor vehicle insurance, 12-month change, April 2024 (not seasonally adjusted)",
    "verified_by_code": true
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

=== DATA INVENTORY (THE ONLY NUMBERS A CHART OR STAT CARD CAN SHOW) ===
TIME SERIES (shot=data_chart):
- `line:s_primary` → Motor Vehicle Insurance CPI: 2019–2026, +52.6% total — U.S. Bureau of Labor Statistics (BLS) & Federal Reserve Economic Data (FRED)
- `line:fred_cusr0000setd` → Motor Vehicle Maintenance & Repair CPI: 2019–2026, +54.0% total — Federal Reserve Economic Data (FRED)
- `line:fred_cusr0000seta02` → Used Cars & Trucks CPI: 2019–2026, +29.1% total — Federal Reserve Economic Data (FRED)
- `line:fred_cpiaucsl` → Overall Consumer Price Index (CPI): 2019–2026, +30.0% total — Federal Reserve Economic Data (FRED)
COMPARISON BARS (shot=data_chart):
- `bars:s_comparison` → Cumulative Change (2019–2026): Used Cars & Trucks CPI 29.1%; Overall Consumer Price Index (CPI) 30%; Motor Vehicle Insurance CPI 52.6%; Motor Vehicle Maintenance & Repair CPI 54% — U.S. Bureau of Labor Statistics & FRED (Python computed)
SINGLE FIGURES (shot=stat_callout):
- `stat:f_cusr0000sete` → shows **+52.6%** (Motor Vehicle Insurance CPI rose +52.6% from 2019 to 2026 (+6.2% CAGR)) — U.S. Bureau of Labor Statistics (BLS)
- `stat:f_cusr0000setd` → shows **+54.0%** (Motor Vehicle Maintenance & Repair CPI rose +54.0% from 2019 to 2026 (+6.4% CAGR)) — Federal Reserve Economic Data (FRED)
- `stat:f_cusr0000seta02` → shows **+29.1%** (Used Cars & Trucks CPI rose +29.1% from 2019 to 2026 (+3.7% CAGR)) — Federal Reserve Economic Data (FRED)
- `stat:f_cpiaucsl` → shows **+30.0%** (Overall Consumer Price Index (CPI) rose +30.0% from 2019 to 2026 (+3.8% CAGR)) — Federal Reserve Economic Data (FRED)
- `stat:fact_1` → shows **55%** (Auto insurance rates climbed on average between February 2020 and late 2025/2026.) — Risk & Insurance
- `stat:fact_2` → shows **22.6%** (Motor vehicle insurance CPI rose 22.6% over 12 months to April 2024, the peak of the surge.) — U.S. Bureau of Labor Statistics (BLS)
- `stat:fact_3` → shows **14.4%** (Personal auto premiums were raised in 2023.) — Risk & Insurance
- `stat:fact_4` → shows **12.8%** (Personal auto premiums were raised in 2024.) — Risk & Insurance
- `stat:fact_5` → shows **$31,537** (The average loss per commercial auto claim escalated in 2025.) — Risk & Insurance
- `stat:mech_1` → shows **$4.9B** ($4.9 billion in underwriting losses in 2024) — Risk & Insurance
- `stat:mech_2` → shows **23.1%** (23.1% total loss frequency) — CCC Intelligent Solutions
- `stat:mech_3` → shows **$274.8B–$337B** ($274.8 billion to $337 billion in excess losses) — Insurance Information Institute

ACTIVE CHAPTER ASSIGNMENT (WRITE ONLY THIS CHAPTER):
- Chapter 1: The Safe-Driver Contradiction (~45s)
  Key Question: Why did U.S. motor vehicle insurance prices climb 52.6% since 2019—a 6.2% annual compound rate outpacing broader inflation—even for drivers with spotless records?
  Assigned Scope / Mechanisms: Macro divergence between Motor Vehicle Insurance CPI (52.6% since 2019) and general consumer inflation, pivoting immediately into repair complexity within 15 seconds with no redundant title card

RESERVED FOR LATER CHAPTERS (TEASE ONLY — DO NOT SPOIL THEIR SPECIFIC STATS, CARRIER RATIOS, OR PUNCHLINES IN THIS CHAPTER):
- Chapter 2: Built to Be Written Off (~125s) — Why are minor collisions now pushing vehicle total loss frequency to record highs across the U.S. fleet? [RESERVED: Total Loss Frequency Peak (CCC Intelligent Solutions): aluminum panels, specialized bonding agents, and embedded repair complexities turning routine fender-benders into structural write-offs]
- Chapter 3: The Courtroom Multiplier (~125s) — How did third-party litigation funding and aggressive courtroom verdicts turn routine liability claims into billions in excess losses? [RESERVED: Social Inflation and Excess Losses (Triple-I): U.S. auto and general liability insurers absorbing billions in excess losses driven by litigation trends and third-party litigation funding]
- Chapter 4: The Commercial Capital Squeeze (~125s) — How did years of severe underwriting losses in commercial auto reshape pricing discipline across the entire property and casualty sector? [RESERVED: Commercial Auto Underwriting Losses (AM Best): severe underwriting losses and structural distress across U.S. commercial auto insurers tightening industry-wide capital and rate floors]
- Chapter 5: The Permanent Cost Floor (~30s) — Why will auto insurance premiums stay structurally elevated even after broader consumer inflation cools? [RESERVED: Single unified synthesis of the three locked-in cost floors—repair complexity, legal costs, and insurer capital—with no chapter-by-chapter recap and no repeated figures]

PRODUCER NOTE (MUST HONOR):
# Producer note: rebuild of episode 1

This is a rewrite of an earlier cut. Fixes an external review asked for:
- Open on the contradiction, and reach the first mechanism within 15 seconds: no title card that just repeats 52.6%.
- Say each figure once. Do not re-state $4.9 billion / $10 billion or 52.6% later "for emphasis".
- The final chapter is a 25–30 second conclusion: one synthesis of the three cost floors (repair complexity, legal costs, insurer capital), no recap of each chapter.
- The three pressures are introduced in the same order as the chapters: repairs, then courtrooms, then commercial losses.

## Finished visuals you may reuse
These images already exist. When a beat's line genuinely matches one, add a line `AssetFile: <file name>` to that beat (same shot type as listed, and copy the listed Source / SourceURL / DatasetOrDate exactly). Use each file at most once, and never bend the narration to fit an image. Beats without a matching image are fine: they get new visuals later.
- `b01_renewal_shock.mp4` (illustration/hero) — shows: The Renewal Bill Shock. Warm daylight editorial studio photograph on `#F4F1EA` warm paper desk showing car keys beside a crisp, legible redacted state Department of Insurance / SERFF rate-increa | Source: U.S. Bureau of Labor Statistics (BLS) | SourceURL: https://data.bls.gov/timeseries/CUSR0000SETE | DatasetOrDate: BLS CUSR0000SETE (2019-01 to 2026-10)
- `b04_annual_climb.png` (clipping) — shows: A 6.2% Yearly Pace. Archival print-editorial clipping of the BLS Consumer Price Index series table on `#EAE4D7` newsprint with subtle paper grain, `#1A1918` `IBM Plex Mono` figures showing t | Source: U.S. Bureau of Labor Statistics (BLS) | SourceURL: https://data.bls.gov/timeseries/CUSR0000SETE | DatasetOrDate: BLS CUSR0000SETE (2019-01 to 2026-10)
- `b07_bridge_bodyshop.png` (illustration/hero) — shows: Inside the Modern Body Shop. Archival `#1A1918` ink technical cutaway illustration of a modern sedan front bumper and aluminum body panels on `#F4F1EA` warm paper with `#C62E24` crimson callout lines | Source: CCC Intelligent Solutions | SourceURL: https://ir.cccis.com/news-releases/news-release-details/ccc-crash-course-2026-report-finds-higher-severity-and-record | DatasetOrDate: 2026
- `b08_body_shop_opener.png` (clipping) — shows: A Minor Dent, A Major Bill. Primary-source **CCC Crash Course 2026 Report** data page on `#EAE4D7` paper over `#F4F1EA` warm paper showing the `+54.0%` FRED Motor Vehicle Maintenance & Repair CPI cl | Source: CCC Intelligent Solutions | SourceURL: https://ir.cccis.com/news-releases/news-release-details/ccc-crash-course-2026-report-finds-higher-severity-and-record | DatasetOrDate: 2026
- `b10_one_in_four.png` (clipping) — shows: Nearly One in Four Cars Written Off. Tactile newsprint clipping of the CCC Crash Course 2026 Report laid over #EAE4D7 paper on a #F4F1EA background, with Total Loss Frequency 23.1% underlined in #C62E24 crim | Source: CCC Intelligent Solutions | SourceURL: https://ir.cccis.com/news-releases/news-release-details/ccc-crash-course-2026-report-finds-higher-severity-and-record | DatasetOrDate: 2026
- `b11_old_steel_bumpers.png` (illustration/hero) — shows: When Steel Could Be Hammered Straight. Print-editorial technical drafting illustration in #1A1918 archival ink on warm #F4F1EA paper depicting a classic stamped-steel bumper assembly with simple bolt points ac | Source: CCC Intelligent Solutions | SourceURL: https://ir.cccis.com/news-releases/news-release-details/ccc-crash-course-2026-report-finds-higher-severity-and-record | DatasetOrDate: 2026
- `b19_total_loss_threshold.png` (clipping) — shows: Crossing the Total-Loss Threshold. Tactile clipping from the CCC Crash Course 2026 Report on #EAE4D7 paper showing a dashed #1A1918 Total-Loss Threshold rule crossed by a rising #C62E24 repair cost bar. | Source: CCC Intelligent Solutions | SourceURL: https://ir.cccis.com/news-releases/news-release-details/ccc-crash-course-2026-report-finds-higher-severity-and-record | DatasetOrDate: 2026
- `b21_loss_severity.png` (clipping) — shows: Totaled Cars Drive Up Loss Severity. Primary-source clipping from the CCC Crash Course 2026 Report on #EAE4D7 paper over #F4F1EA background with Higher Severity highlighted in #B87314 ochre ink alongside #1A | Source: CCC Intelligent Solutions | SourceURL: https://ir.cccis.com/news-releases/news-release-details/ccc-crash-course-2026-report-finds-higher-severity-and-record | DatasetOrDate: 2026
- `b23_bridge_courtroom.png` (clipping) — shows: From the Body Shop to the Courtroom. Archival #EAE4D7 clipping of the Insurance Information Institute report headline Rising Litigation Adds Pressure to Auto Liability Costs laid on warm #F4F1EA paper with a | Source: Insurance Information Institute | SourceURL: https://www.iii.org/blog/rising-litigation-adds-pressure-to-auto-liability-costs | DatasetOrDate: 2016 through 2025
- `b24_courtroom_shift.png` (illustration/hero) — shows: Inside the Auto Liability Courtroom. Warm paper `#F4F1EA` editorial ink `#1A1918` illustration of a civil courtroom bench and legal docket on `#EAE4D7` textured stock, accented with `#C62E24` crimson rules, | Source: Insurance Information Institute | SourceURL: https://www.iii.org/blog/rising-litigation-adds-pressure-to-auto-liability-costs | DatasetOrDate: 2016 through 2025
- `b25_social_inflation.png` (clipping) — shows: Triple-I Flags Social Inflation. Tactile print clipping of the Insurance Information Institute report "Rising Litigation Adds Pressure to Auto Liability Costs" on `#EAE4D7` paper over `#F4F1EA` backgroun | Source: Insurance Information Institute | SourceURL: https://www.iii.org/blog/rising-litigation-adds-pressure-to-auto-liability-costs | DatasetOrDate: 2016 through 2025
- `b28_excess_defined.png` (clipping) — shows: Beyond Normal Economic Inflation. Annotated `#EAE4D7` excerpt from Triple-I's auto liability report mounted on `#F4F1EA` paper, featuring a `#1A1918` ink callout defining excess losses above baseline infl | Source: Insurance Information Institute | SourceURL: https://www.iii.org/blog/rising-litigation-adds-pressure-to-auto-liability-costs | DatasetOrDate: 2016 through 2025
- `b29_litigation_funding.png` (illustration/hero) — shows: Third-Party Litigation Funding Enters. Archival ink `#1A1918` cutaway diagram on warm `#F4F1EA` paper illustrating outside investor capital flowing into a legal case folder on `#EAE4D7` stock, accented with `# | Source: Insurance Information Institute | SourceURL: https://www.iii.org/blog/rising-litigation-adds-pressure-to-auto-liability-costs | DatasetOrDate: 2016 through 2025
- `b30_liability_swell.png` (clipping) — shows: Longer Fights, Larger Liability Claims. Primary-source print clipping from the Insurance Information Institute report on `#EAE4D7` stock over `#F4F1EA` paper, underlining auto liability pressure and litigation | Source: Insurance Information Institute | SourceURL: https://www.iii.org/blog/rising-litigation-adds-pressure-to-auto-liability-costs | DatasetOrDate: 2016 through 2025
- `b34_april_2024_peak.png` (clipping) — shows: Annualized Spikes Hit 22.6% in April 2024. Tactile print clipping from Captive.com mounted on `#EAE4D7` archival paper over `#F4F1EA` background, circling the `22.6%` April 2024 annualized rate spike in crimson `# | Source: U.S. Bureau of Labor Statistics (BLS) | SourceURL: https://data.bls.gov/timeseries/CUUR0000SETE | DatasetOrDate: CPI-U motor vehicle insurance, 12-month change, April 2024 (not seasonally adjusted)
- `b37_dual_squeeze.png` (clipping) — shows: Repair Bills Meet Courtroom Severity. Paired `#EAE4D7` editorial report clippings on `#F4F1EA` warm paper contrasting "Physical Repair Complexity" in `#B87314` ochre beside "Auto Liability Litigation" in `#C6 | Source: Insurance Information Institute | SourceURL: https://www.iii.org/blog/rising-litigation-adds-pressure-to-auto-liability-costs | DatasetOrDate: 2016 through 2025
- `b40_commercial_bleed.png` (illustration/hero) — shows: Commercial Fleets Under Pressure. Daylight editorial illustration on `#F4F1EA` warm paper with subtle paper grain showing a line of commercial delivery vans and box trucks drafted in `#1A1918` archival in | Source: Risk & Insurance | SourceURL: https://riskandinsurance.com/commercial-auto-underwriting-results-show-signs-of-long-awaited-improvement-am-best/ | DatasetOrDate: 2024
- `b42_multi_year_deficit.png` (clipping) — shows: Cumulative Losses Top $10 Billion. Primary-source Captive.com industry report clipping resting on `#EAE4D7` tactile paper over `#F4F1EA` background, with the actual "$10 billion" cumulative commercial auto | Source: Captive.com | SourceURL: https://www.captive.com/news/us-commercial-auto-insurers-struggle-as-losses-top-10-billion | DatasetOrDate: 2025
- `b45_commercial_stackup.png` (clipping) — shows: AM Best Commercial Auto Review. Primary-source AM Best Commercial Auto Segment Financial Table on `#EAE4D7` paper over `#F4F1EA` background showing the verified `$31,537` average commercial auto claim ( | Source: Risk & Insurance | SourceURL: https://riskandinsurance.com/commercial-auto-underwriting-results-show-signs-of-long-awaited-improvement-am-best/ | DatasetOrDate: 2025-2026
- `b46_contagion_to_personal.png` (illustration/hero) — shows: Losses Spill Into Personal Policies. Print-editorial archival cutaway illustration on `#F4F1EA` warm paper in `#1A1918` ink showing commercial fleet underwriting folders feeding into personal auto renewal en | Source: Risk & Insurance | SourceURL: https://riskandinsurance.com/commercial-auto-underwriting-results-show-signs-of-long-awaited-improvement-am-best/ | DatasetOrDate: 2025-2026
- `b47_capital_pool.png` (clipping) — shows: Shared P&C Capital Allocation. Primary-source P&C Statutory Financial Statement / Policyholder Surplus Table on `#EAE4D7` paper over `#F4F1EA` background showing the `$4.9B` `2024` commercial auto unde | Source: Risk & Insurance | SourceURL: https://riskandinsurance.com/commercial-auto-underwriting-results-show-signs-of-long-awaited-improvement-am-best/ | DatasetOrDate: 2025-2026
- `b49_long_awaited_turn.png` (clipping) — shows: Early Signs of Stabilization. Primary-source AM Best Multi-Year Commercial Auto Underwriting Table on `#EAE4D7` paper over `#F4F1EA` background contrasting cumulative losses above `$10B` with AM Best' | Source: Risk & Insurance | SourceURL: https://riskandinsurance.com/commercial-auto-underwriting-results-show-signs-of-long-awaited-improvement-am-best/ | DatasetOrDate: 2025-2026
- `b56_sticky_shop_floor.png` (clipping) — shows: Sticky Labor and Parts Costs. Side-by-side print clipping on `#EAE4D7` paper over `#F4F1EA` warm background contrasting cooled Used Cars CPI listings in `#1D4ED8` highlight blue against locked-in shop | Source: Federal Reserve Economic Data (FRED) | SourceURL: https://fred.stlouisfed.org/series/CUSR0000SETD | DatasetOrDate: FRED CUSR0000SETA02 & CUSR0000SETD (2019-01-01 to 2026-10-01)
- `b58_two_forces_locked.png` (illustration/hero) — shows: Physical Complexity Meets Legal Inflation. Archival `#1A1918` ink cutaway editorial illustration on `#F4F1EA` warm paper pairing aluminum body panels and bonding seams with a courtroom gavel, accented in `#B87314` | Source: CCC Intelligent Solutions | SourceURL: https://ir.cccis.com/news-releases/news-release-details/ccc-crash-course-2026-report-finds-higher-severity-and-record | DatasetOrDate: 2026
- `b62_litigation_pressure.png` (clipping) — shows: Legal Inflation Keeps Climbing. Excerpted Insurance Information Institute report page mounted on `#EAE4D7` warm paper with `#1A1918` ink margin notes highlighting third-party litigation funding and auto | Source: Insurance Information Institute | SourceURL: https://www.iii.org/blog/rising-litigation-adds-pressure-to-auto-liability-costs | DatasetOrDate: 2016 through 2025
- `b67_household_squeeze.png` (illustration/hero) — shows: A Permanent Household Budget Burden. Warm daylight editorial photograph on `#F4F1EA` tones of a driver holding a paper auto policy renewal beside car keys on a wooden kitchen table, framed with `#CFC8B8` pri | Source: U.S. Bureau of Labor Statistics (BLS) & Federal Reserve Economic Data (FRED) | SourceURL: https://data.bls.gov/timeseries/CUSR0000SETE | DatasetOrDate: BLS CUSR0000SETE (2019-01 to 2026-10); FRED CUSR0000SETD (2019-01-01 to 2026-10-01)

=== NON-NEGOTIABLE DOCUMENTARY WRITING RULES ===
1. OPENING HOOK (Sentence 1, max ~14 words): The first sentence must open a loop the viewer needs closed: a contradiction ("X should be cheaper. It isn't."), a surprising number set against what people expect, or a sharp question the video answers. Make it concrete (a real number from the dossier, a named thing, a real place), never a scene-setting instruction: NO "Open your…", "Imagine…", "Picture this…", "Have you ever…", "Look at…", "In today's world…". Sentence 2 may raise the stakes; the payoff waits until the video explains it. NEVER use abstract AI throat-clearing: "household ledgers", "macroeconomic baselines", "shifted dramatically upward", "sharp shock", "stark trajectory", "cost structure fractured", "unprecedented pace", "welcome back", "let's dive in".
2. STRICT CHAPTER SCOPE & NO REPETITIVE PADDING (NO SPOILERS FOR CHAPTERS 2–5): Stay strictly inside Chapter 1's assigned arc (The Safe-Driver Contradiction). Keep Chapter 1 crisp at ~45 seconds (6–8 tight beats, ~105–125 spoken words) so viewers reach Mechanism #1 before 0:50—never pad one macro percentage across 2 minutes! Do NOT dump stats, carrier combined ratios, or underwriting turnarounds reserved for later chapters inside Chapter 1! In your closing bridge beat, TEASE the upcoming chapters' questions without giving away their numbers or punchlines.
3. STRICT PER-BEAT PROVENANCE & ZERO INVENTED NUMBERS: Every single beat MUST cite its OWN exact `Source:`, `SourceURL:`, and `DatasetOrDate:` from the dossier above. NEVER attribute an industry study or a company's figure to a government statistics agency (or vice versa)! NEVER invent any dollar figure, percentage, carrier loss, or study not in the Grounded Dossier above.
4. PLAIN-ENGLISH JARGON TRANSLATION: Whenever you introduce a technical finance, insurance, or macro term (such as "CAGR", "basis points", or an industry ratio), immediately translate it into plain English in one short phrase on first use (e.g., "a 103 percent ratio—meaning it paid out a dollar and three cents for every dollar it took in").
5. EXPLICIT TIME CUES ON YEAR SHIFTS: Keep chronology crystal clear. Whenever narration shifts backward or forward in time (e.g., jumping from 2024 data back to 2023 figures, or from 2020 to 2026), state the explicit year aloud in that sentence ("Back in 2023...", "By early 2024...") so listeners never lose track of the timeline.
6. ANTI-LLM NATURAL VOICE, BREATHING ROOM & VISUAL GROUNDING:
   - Use natural spoken contractions (`it's`, `here's`, `that's`, `didn't`, `won't`). Avoid stiff uncontracted phrasing (`"it is not"`, `"here is the"`, `"it is easy to"`).
   - STRICTLY BAN AI transitional clichés: `"rewind the tape"`, `"budget emergencies"`, `"hidden forces emerge"`, `"chalk all of this up to"`, `"vanished fast"`, `"follow the money"`.
   - NEVER explain basic math to finance viewers (ban filler like `"meaning higher rates stacked on top of higher rates year after year"`).
   - Narration MUST ONLY reference items, categories, or headlines actually visible in THAT beat's graphic—never mention items absent from the on-screen visual.
   - Aim for at most ONE key statistic per beat, and include narrative/explanatory beats so key facts land cleanly without machine-gunning 15+ figures in 75 seconds.
7. SPOKEN-FIRST ENGLISH FOR TTS:
   - Write natural spoken English. NEVER include `=`, parentheses `()`, base-period strings like `1982-84`, or `"jump of plus X%"`.
   - Spell out single-digit counts before nouns ("four ultrasonic sensors", "two states", "three carriers") so TTS never blurs "4" with "for" or "2" with "to".
   - Mix crisp 4-8 word punchy sentences with 14-22 word analytical sentences for human rhythm.
8. SHOTLIST PACING & REAL PRIMARY-SOURCE ARTIFACTS (`4 to 7 seconds per beat`):
   - Number beat IDs sequentially starting at `b01_<short_slug>` (then `b02_...`). Use `act=hook` on beat 1 and `act=act1` on the remaining Chapter 1 beats.
   - NEVER emit two consecutive beats with the same `shot=` type; use 1-3 `media_or_3d_hero` beats per chapter, and no shot type may fill more than 45% of the beats.
   - Alternate cleanly across these 4 shot types (`shot=`):
     - `data_chart` (a time series or comparison bars from the DATA INVENTORY)
     - `stat_callout` (brief kinetic single-figure punch from the DATA INVENTORY)
     - `editorial_clipping` (REAL primary-source artifacts only: actual regulatory filings, company earnings tables, research report pages, official statistics releases, or real documents with actual numbers — NEVER blank `■■■■` forms or fabricated CSS newspaper mockups)
     - `media_or_3d_hero` (a real photo, an editorial illustration, a Blender 3D clip, or a CUSTOM SCENE)
   - CUSTOM SCENES (2-4 per episode, never more than one per chapter, at the moments a mechanism is hardest to picture): a `media_or_3d_hero` beat with `CustomComponent: <PascalCaseName>` and `SceneBrief: <one or two sentences: what moves, in what order, synced to which spoken phrase>`. A custom scene is a bespoke animated diagram (a threshold being crossed, money flowing between parties, parts stacking into a cost), drawn with shapes and short labels — it shows NO number that is not in the DATA INVENTORY. Each scene name is used once.
9. DATA BEATS ARE BUDGETED — EVERY CHART AND STAT CARD NAMES ITS DATA:
   - Every `data_chart` and `stat_callout` beat MUST include a `Data:` line with one ref from the DATA INVENTORY (copy it exactly). Other shot types have no `Data:` line.
   - `data_chart` takes `line:` or `bars:` refs; `stat_callout` takes one `stat:` ref. Combine two time series on one chart with `line:<a> + line:<b>`.
   - Each `stat:` and `bars:` ref may be used by ONE beat in the whole episode. A `line:` series may be used by at most 2 beats, and a reuse MUST change the emphasis: `line:<id>@<label>` draws up to that label and marks it; `line:<id>@<label>..` zooms from that label to the end.
   - NEVER use a ref marked USED UP. When the inventory runs out, carry the argument with `editorial_clipping` and `media_or_3d_hero` beats instead — never invent a number or reuse a chart.
   - A `stat_callout` beat's narration MUST say its figure in digits exactly as the inventory shows it (e.g. "22.6 percent", "$4.9 billion"), and its `Source:` / `SourceURL:` / `DatasetOrDate:` MUST be that inventory item's own source.
   - Every `VisualDirection:` MUST strictly match the Channel Art Direction above.
   - Emit ONLY 1 `[CUE ...]` line per beat referencing an exact verbatim phrase from THAT beat's narration (never repeat cues from other beats).
   - Sound effects are rare: add `sfx=` to a cue ONLY on a chapter's first beat or a `Voice: key` beat (about one per chapter). Every other cue has no `sfx=`.
10. KEY LINES (optional): The opener and the final beat are always voiced with the channel's crisper premium voice. You MAY add a `Voice: key` line to at most 3 other beats in the whole episode — only the biggest reveal or turning-point lines. Most beats have no `Voice:` line.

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

## Beat: b02_... | shot=data_chart | act=...
Chapter: ...
Headline: ...
Source: <the inventory item's source>
SourceURL: ...
DatasetOrDate: ...
Data: <one ref from the DATA INVENTORY, e.g. line:<series_id>>
VisualDirection: ...

## Beat: ... | shot=data_chart | act=act1 | pause=450ms | duration=7s
...


---

You are writing Chapter 2 (~125 seconds spoken (19–25 beats, ~287–325 spoken words total), part of a 7-minute documentary) for "Macro Signal" (Follow the hidden money behind the headlines.).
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
    "claim": "Motor vehicle insurance CPI rose 22.6% over 12 months to April 2024, the peak of the surge.",
    "value": "22.6",
    "unit": "percent",
    "source_name": "U.S. Bureau of Labor Statistics (BLS)",
    "source_url": "https://data.bls.gov/timeseries/CUUR0000SETE",
    "dataset_or_date": "CPI-U motor vehicle insurance, 12-month change, April 2024 (not seasonally adjusted)",
    "verified_by_code": true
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

=== DATA INVENTORY (THE ONLY NUMBERS A CHART OR STAT CARD CAN SHOW) ===
TIME SERIES (shot=data_chart):
- `line:s_primary` → Motor Vehicle Insurance CPI: 2019–2026, +52.6% total — U.S. Bureau of Labor Statistics (BLS) & Federal Reserve Economic Data (FRED)  [used 1/2]
- `line:fred_cusr0000setd` → Motor Vehicle Maintenance & Repair CPI: 2019–2026, +54.0% total — Federal Reserve Economic Data (FRED)
- `line:fred_cusr0000seta02` → Used Cars & Trucks CPI: 2019–2026, +29.1% total — Federal Reserve Economic Data (FRED)
- `line:fred_cpiaucsl` → Overall Consumer Price Index (CPI): 2019–2026, +30.0% total — Federal Reserve Economic Data (FRED)  [used 1/2]
COMPARISON BARS (shot=data_chart):
- `bars:s_comparison` → Cumulative Change (2019–2026): Used Cars & Trucks CPI 29.1%; Overall Consumer Price Index (CPI) 30%; Motor Vehicle Insurance CPI 52.6%; Motor Vehicle Maintenance & Repair CPI 54% — U.S. Bureau of Labor Statistics & FRED (Python computed)
SINGLE FIGURES (shot=stat_callout):
- `stat:f_cusr0000sete` → shows **+52.6%** (Motor Vehicle Insurance CPI rose +52.6% from 2019 to 2026 (+6.2% CAGR)) — U.S. Bureau of Labor Statistics (BLS)
- `stat:f_cusr0000setd` → shows **+54.0%** (Motor Vehicle Maintenance & Repair CPI rose +54.0% from 2019 to 2026 (+6.4% CAGR)) — Federal Reserve Economic Data (FRED)
- `stat:f_cusr0000seta02` → shows **+29.1%** (Used Cars & Trucks CPI rose +29.1% from 2019 to 2026 (+3.7% CAGR)) — Federal Reserve Economic Data (FRED)  [USED UP — do not use]
- `stat:f_cpiaucsl` → shows **+30.0%** (Overall Consumer Price Index (CPI) rose +30.0% from 2019 to 2026 (+3.8% CAGR)) — Federal Reserve Economic Data (FRED)
- `stat:fact_1` → shows **55%** (Auto insurance rates climbed on average between February 2020 and late 2025/2026.) — Risk & Insurance
- `stat:fact_2` → shows **22.6%** (Motor vehicle insurance CPI rose 22.6% over 12 months to April 2024, the peak of the surge.) — U.S. Bureau of Labor Statistics (BLS)
- `stat:fact_3` → shows **14.4%** (Personal auto premiums were raised in 2023.) — Risk & Insurance
- `stat:fact_4` → shows **12.8%** (Personal auto premiums were raised in 2024.) — Risk & Insurance
- `stat:fact_5` → shows **$31,537** (The average loss per commercial auto claim escalated in 2025.) — Risk & Insurance
- `stat:mech_1` → shows **$4.9B** ($4.9 billion in underwriting losses in 2024) — Risk & Insurance
- `stat:mech_2` → shows **23.1%** (23.1% total loss frequency) — CCC Intelligent Solutions
- `stat:mech_3` → shows **$274.8B–$337B** ($274.8 billion to $337 billion in excess losses) — Insurance Information Institute

ACTIVE CHAPTER ASSIGNMENT (WRITE ONLY THIS CHAPTER):
- Chapter 2: Built to Be Written Off (~125s)
  Key Question: Why are minor collisions now pushing vehicle total loss frequency to record highs across the U.S. fleet?
  Assigned Scope / Mechanisms: Total Loss Frequency Peak (CCC Intelligent Solutions): aluminum panels, specialized bonding agents, and embedded repair complexities turning routine fender-benders into structural write-offs

RESERVED FOR LATER CHAPTERS (TEASE ONLY — DO NOT SPOIL THEIR SPECIFIC STATS, CARRIER RATIOS, OR PUNCHLINES IN THIS CHAPTER):
- Chapter 3: The Courtroom Multiplier (~125s) — How did third-party litigation funding and aggressive courtroom verdicts turn routine liability claims into billions in excess losses? [RESERVED: Social Inflation and Excess Losses (Triple-I): U.S. auto and general liability insurers absorbing billions in excess losses driven by litigation trends and third-party litigation funding]
- Chapter 4: The Commercial Capital Squeeze (~125s) — How did years of severe underwriting losses in commercial auto reshape pricing discipline across the entire property and casualty sector? [RESERVED: Commercial Auto Underwriting Losses (AM Best): severe underwriting losses and structural distress across U.S. commercial auto insurers tightening industry-wide capital and rate floors]
- Chapter 5: The Permanent Cost Floor (~30s) — Why will auto insurance premiums stay structurally elevated even after broader consumer inflation cools? [RESERVED: Single unified synthesis of the three locked-in cost floors—repair complexity, legal costs, and insurer capital—with no chapter-by-chapter recap and no repeated figures]

=== PRIOR CHAPTERS ALREADY WRITTEN (DO NOT REPEAT — CONTINUE SEAMLESSLY) ===
Chapter 1 (The Safe-Driver Contradiction) — Covered: The Renewal Bill Shock; Outpacing Everyday Inflation; Pressure One: Modern Repair Complexity; Pressure Two: Courtroom Liability; Pressure Three: Commercial Auto Losses; Vehicle Prices Cooled, Premiums Didn't
Closing beat narration: To see why those bills won't come down, we start inside the modern American body shop.
Do NOT re-introduce the episode or re-state numbers already delivered above. Pick up directly from the prior chapter's closing bridge.

PRODUCER NOTE (MUST HONOR):
# Producer note: rebuild of episode 1

This is a rewrite of an earlier cut. Fixes an external review asked for:
- Open on the contradiction, and reach the first mechanism within 15 seconds: no title card that just repeats 52.6%.
- Say each figure once. Do not re-state $4.9 billion / $10 billion or 52.6% later "for emphasis".
- The final chapter is a 25–30 second conclusion: one synthesis of the three cost floors (repair complexity, legal costs, insurer capital), no recap of each chapter.
- The three pressures are introduced in the same order as the chapters: repairs, then courtrooms, then commercial losses.

## Finished visuals you may reuse
These images already exist. When a beat's line genuinely matches one, add a line `AssetFile: <file name>` to that beat (same shot type as listed, and copy the listed Source / SourceURL / DatasetOrDate exactly). Use each file at most once, and never bend the narration to fit an image. Beats without a matching image are fine: they get new visuals later.
- `b01_renewal_shock.mp4` (illustration/hero) — shows: The Renewal Bill Shock. Warm daylight editorial studio photograph on `#F4F1EA` warm paper desk showing car keys beside a crisp, legible redacted state Department of Insurance / SERFF rate-increa | Source: U.S. Bureau of Labor Statistics (BLS) | SourceURL: https://data.bls.gov/timeseries/CUSR0000SETE | DatasetOrDate: BLS CUSR0000SETE (2019-01 to 2026-10)
- `b04_annual_climb.png` (clipping) — shows: A 6.2% Yearly Pace. Archival print-editorial clipping of the BLS Consumer Price Index series table on `#EAE4D7` newsprint with subtle paper grain, `#1A1918` `IBM Plex Mono` figures showing t | Source: U.S. Bureau of Labor Statistics (BLS) | SourceURL: https://data.bls.gov/timeseries/CUSR0000SETE | DatasetOrDate: BLS CUSR0000SETE (2019-01 to 2026-10)
- `b07_bridge_bodyshop.png` (illustration/hero) — shows: Inside the Modern Body Shop. Archival `#1A1918` ink technical cutaway illustration of a modern sedan front bumper and aluminum body panels on `#F4F1EA` warm paper with `#C62E24` crimson callout lines | Source: CCC Intelligent Solutions | SourceURL: https://ir.cccis.com/news-releases/news-release-details/ccc-crash-course-2026-report-finds-higher-severity-and-record | DatasetOrDate: 2026
- `b08_body_shop_opener.png` (clipping) — shows: A Minor Dent, A Major Bill. Primary-source **CCC Crash Course 2026 Report** data page on `#EAE4D7` paper over `#F4F1EA` warm paper showing the `+54.0%` FRED Motor Vehicle Maintenance & Repair CPI cl | Source: CCC Intelligent Solutions | SourceURL: https://ir.cccis.com/news-releases/news-release-details/ccc-crash-course-2026-report-finds-higher-severity-and-record | DatasetOrDate: 2026
- `b10_one_in_four.png` (clipping) — shows: Nearly One in Four Cars Written Off. Tactile newsprint clipping of the CCC Crash Course 2026 Report laid over #EAE4D7 paper on a #F4F1EA background, with Total Loss Frequency 23.1% underlined in #C62E24 crim | Source: CCC Intelligent Solutions | SourceURL: https://ir.cccis.com/news-releases/news-release-details/ccc-crash-course-2026-report-finds-higher-severity-and-record | DatasetOrDate: 2026
- `b11_old_steel_bumpers.png` (illustration/hero) — shows: When Steel Could Be Hammered Straight. Print-editorial technical drafting illustration in #1A1918 archival ink on warm #F4F1EA paper depicting a classic stamped-steel bumper assembly with simple bolt points ac | Source: CCC Intelligent Solutions | SourceURL: https://ir.cccis.com/news-releases/news-release-details/ccc-crash-course-2026-report-finds-higher-severity-and-record | DatasetOrDate: 2026
- `b19_total_loss_threshold.png` (clipping) — shows: Crossing the Total-Loss Threshold. Tactile clipping from the CCC Crash Course 2026 Report on #EAE4D7 paper showing a dashed #1A1918 Total-Loss Threshold rule crossed by a rising #C62E24 repair cost bar. | Source: CCC Intelligent Solutions | SourceURL: https://ir.cccis.com/news-releases/news-release-details/ccc-crash-course-2026-report-finds-higher-severity-and-record | DatasetOrDate: 2026
- `b21_loss_severity.png` (clipping) — shows: Totaled Cars Drive Up Loss Severity. Primary-source clipping from the CCC Crash Course 2026 Report on #EAE4D7 paper over #F4F1EA background with Higher Severity highlighted in #B87314 ochre ink alongside #1A | Source: CCC Intelligent Solutions | SourceURL: https://ir.cccis.com/news-releases/news-release-details/ccc-crash-course-2026-report-finds-higher-severity-and-record | DatasetOrDate: 2026
- `b23_bridge_courtroom.png` (clipping) — shows: From the Body Shop to the Courtroom. Archival #EAE4D7 clipping of the Insurance Information Institute report headline Rising Litigation Adds Pressure to Auto Liability Costs laid on warm #F4F1EA paper with a | Source: Insurance Information Institute | SourceURL: https://www.iii.org/blog/rising-litigation-adds-pressure-to-auto-liability-costs | DatasetOrDate: 2016 through 2025
- `b24_courtroom_shift.png` (illustration/hero) — shows: Inside the Auto Liability Courtroom. Warm paper `#F4F1EA` editorial ink `#1A1918` illustration of a civil courtroom bench and legal docket on `#EAE4D7` textured stock, accented with `#C62E24` crimson rules, | Source: Insurance Information Institute | SourceURL: https://www.iii.org/blog/rising-litigation-adds-pressure-to-auto-liability-costs | DatasetOrDate: 2016 through 2025
- `b25_social_inflation.png` (clipping) — shows: Triple-I Flags Social Inflation. Tactile print clipping of the Insurance Information Institute report "Rising Litigation Adds Pressure to Auto Liability Costs" on `#EAE4D7` paper over `#F4F1EA` backgroun | Source: Insurance Information Institute | SourceURL: https://www.iii.org/blog/rising-litigation-adds-pressure-to-auto-liability-costs | DatasetOrDate: 2016 through 2025
- `b28_excess_defined.png` (clipping) — shows: Beyond Normal Economic Inflation. Annotated `#EAE4D7` excerpt from Triple-I's auto liability report mounted on `#F4F1EA` paper, featuring a `#1A1918` ink callout defining excess losses above baseline infl | Source: Insurance Information Institute | SourceURL: https://www.iii.org/blog/rising-litigation-adds-pressure-to-auto-liability-costs | DatasetOrDate: 2016 through 2025
- `b29_litigation_funding.png` (illustration/hero) — shows: Third-Party Litigation Funding Enters. Archival ink `#1A1918` cutaway diagram on warm `#F4F1EA` paper illustrating outside investor capital flowing into a legal case folder on `#EAE4D7` stock, accented with `# | Source: Insurance Information Institute | SourceURL: https://www.iii.org/blog/rising-litigation-adds-pressure-to-auto-liability-costs | DatasetOrDate: 2016 through 2025
- `b30_liability_swell.png` (clipping) — shows: Longer Fights, Larger Liability Claims. Primary-source print clipping from the Insurance Information Institute report on `#EAE4D7` stock over `#F4F1EA` paper, underlining auto liability pressure and litigation | Source: Insurance Information Institute | SourceURL: https://www.iii.org/blog/rising-litigation-adds-pressure-to-auto-liability-costs | DatasetOrDate: 2016 through 2025
- `b34_april_2024_peak.png` (clipping) — shows: Annualized Spikes Hit 22.6% in April 2024. Tactile print clipping from Captive.com mounted on `#EAE4D7` archival paper over `#F4F1EA` background, circling the `22.6%` April 2024 annualized rate spike in crimson `# | Source: U.S. Bureau of Labor Statistics (BLS) | SourceURL: https://data.bls.gov/timeseries/CUUR0000SETE | DatasetOrDate: CPI-U motor vehicle insurance, 12-month change, April 2024 (not seasonally adjusted)
- `b37_dual_squeeze.png` (clipping) — shows: Repair Bills Meet Courtroom Severity. Paired `#EAE4D7` editorial report clippings on `#F4F1EA` warm paper contrasting "Physical Repair Complexity" in `#B87314` ochre beside "Auto Liability Litigation" in `#C6 | Source: Insurance Information Institute | SourceURL: https://www.iii.org/blog/rising-litigation-adds-pressure-to-auto-liability-costs | DatasetOrDate: 2016 through 2025
- `b40_commercial_bleed.png` (illustration/hero) — shows: Commercial Fleets Under Pressure. Daylight editorial illustration on `#F4F1EA` warm paper with subtle paper grain showing a line of commercial delivery vans and box trucks drafted in `#1A1918` archival in | Source: Risk & Insurance | SourceURL: https://riskandinsurance.com/commercial-auto-underwriting-results-show-signs-of-long-awaited-improvement-am-best/ | DatasetOrDate: 2024
- `b42_multi_year_deficit.png` (clipping) — shows: Cumulative Losses Top $10 Billion. Primary-source Captive.com industry report clipping resting on `#EAE4D7` tactile paper over `#F4F1EA` background, with the actual "$10 billion" cumulative commercial auto | Source: Captive.com | SourceURL: https://www.captive.com/news/us-commercial-auto-insurers-struggle-as-losses-top-10-billion | DatasetOrDate: 2025
- `b45_commercial_stackup.png` (clipping) — shows: AM Best Commercial Auto Review. Primary-source AM Best Commercial Auto Segment Financial Table on `#EAE4D7` paper over `#F4F1EA` background showing the verified `$31,537` average commercial auto claim ( | Source: Risk & Insurance | SourceURL: https://riskandinsurance.com/commercial-auto-underwriting-results-show-signs-of-long-awaited-improvement-am-best/ | DatasetOrDate: 2025-2026
- `b46_contagion_to_personal.png` (illustration/hero) — shows: Losses Spill Into Personal Policies. Print-editorial archival cutaway illustration on `#F4F1EA` warm paper in `#1A1918` ink showing commercial fleet underwriting folders feeding into personal auto renewal en | Source: Risk & Insurance | SourceURL: https://riskandinsurance.com/commercial-auto-underwriting-results-show-signs-of-long-awaited-improvement-am-best/ | DatasetOrDate: 2025-2026
- `b47_capital_pool.png` (clipping) — shows: Shared P&C Capital Allocation. Primary-source P&C Statutory Financial Statement / Policyholder Surplus Table on `#EAE4D7` paper over `#F4F1EA` background showing the `$4.9B` `2024` commercial auto unde | Source: Risk & Insurance | SourceURL: https://riskandinsurance.com/commercial-auto-underwriting-results-show-signs-of-long-awaited-improvement-am-best/ | DatasetOrDate: 2025-2026
- `b49_long_awaited_turn.png` (clipping) — shows: Early Signs of Stabilization. Primary-source AM Best Multi-Year Commercial Auto Underwriting Table on `#EAE4D7` paper over `#F4F1EA` background contrasting cumulative losses above `$10B` with AM Best' | Source: Risk & Insurance | SourceURL: https://riskandinsurance.com/commercial-auto-underwriting-results-show-signs-of-long-awaited-improvement-am-best/ | DatasetOrDate: 2025-2026
- `b56_sticky_shop_floor.png` (clipping) — shows: Sticky Labor and Parts Costs. Side-by-side print clipping on `#EAE4D7` paper over `#F4F1EA` warm background contrasting cooled Used Cars CPI listings in `#1D4ED8` highlight blue against locked-in shop | Source: Federal Reserve Economic Data (FRED) | SourceURL: https://fred.stlouisfed.org/series/CUSR0000SETD | DatasetOrDate: FRED CUSR0000SETA02 & CUSR0000SETD (2019-01-01 to 2026-10-01)
- `b58_two_forces_locked.png` (illustration/hero) — shows: Physical Complexity Meets Legal Inflation. Archival `#1A1918` ink cutaway editorial illustration on `#F4F1EA` warm paper pairing aluminum body panels and bonding seams with a courtroom gavel, accented in `#B87314` | Source: CCC Intelligent Solutions | SourceURL: https://ir.cccis.com/news-releases/news-release-details/ccc-crash-course-2026-report-finds-higher-severity-and-record | DatasetOrDate: 2026
- `b62_litigation_pressure.png` (clipping) — shows: Legal Inflation Keeps Climbing. Excerpted Insurance Information Institute report page mounted on `#EAE4D7` warm paper with `#1A1918` ink margin notes highlighting third-party litigation funding and auto | Source: Insurance Information Institute | SourceURL: https://www.iii.org/blog/rising-litigation-adds-pressure-to-auto-liability-costs | DatasetOrDate: 2016 through 2025
- `b67_household_squeeze.png` (illustration/hero) — shows: A Permanent Household Budget Burden. Warm daylight editorial photograph on `#F4F1EA` tones of a driver holding a paper auto policy renewal beside car keys on a wooden kitchen table, framed with `#CFC8B8` pri | Source: U.S. Bureau of Labor Statistics (BLS) & Federal Reserve Economic Data (FRED) | SourceURL: https://data.bls.gov/timeseries/CUSR0000SETE | DatasetOrDate: BLS CUSR0000SETE (2019-01 to 2026-10); FRED CUSR0000SETD (2019-01-01 to 2026-10-01)

=== NON-NEGOTIABLE DOCUMENTARY WRITING RULES ===
1. OPENING HOOK (Sentence 1, max ~14 words): The first sentence must open a loop the viewer needs closed: a contradiction ("X should be cheaper. It isn't."), a surprising number set against what people expect, or a sharp question the video answers. Make it concrete (a real number from the dossier, a named thing, a real place), never a scene-setting instruction: NO "Open your…", "Imagine…", "Picture this…", "Have you ever…", "Look at…", "In today's world…". Sentence 2 may raise the stakes; the payoff waits until the video explains it. NEVER use abstract AI throat-clearing: "household ledgers", "macroeconomic baselines", "shifted dramatically upward", "sharp shock", "stark trajectory", "cost structure fractured", "unprecedented pace", "welcome back", "let's dive in".
2. STRICT CHAPTER SCOPE & NO REPETITIVE PADDING (NO SPOILERS FOR CHAPTERS 3–5): Stay strictly inside Chapter 2's assigned arc (Built to Be Written Off). Stay crisp and information-dense inside Chapter 2 (~125s). Do NOT dump stats, carrier combined ratios, or underwriting turnarounds reserved for later chapters inside Chapter 1! In your closing bridge beat, TEASE the upcoming chapters' questions without giving away their numbers or punchlines.
3. STRICT PER-BEAT PROVENANCE & ZERO INVENTED NUMBERS: Every single beat MUST cite its OWN exact `Source:`, `SourceURL:`, and `DatasetOrDate:` from the dossier above. NEVER attribute an industry study or a company's figure to a government statistics agency (or vice versa)! NEVER invent any dollar figure, percentage, carrier loss, or study not in the Grounded Dossier above.
4. PLAIN-ENGLISH JARGON TRANSLATION: Whenever you introduce a technical finance, insurance, or macro term (such as "CAGR", "basis points", or an industry ratio), immediately translate it into plain English in one short phrase on first use (e.g., "a 103 percent ratio—meaning it paid out a dollar and three cents for every dollar it took in").
5. EXPLICIT TIME CUES ON YEAR SHIFTS: Keep chronology crystal clear. Whenever narration shifts backward or forward in time (e.g., jumping from 2024 data back to 2023 figures, or from 2020 to 2026), state the explicit year aloud in that sentence ("Back in 2023...", "By early 2024...") so listeners never lose track of the timeline.
6. ANTI-LLM NATURAL VOICE, BREATHING ROOM & VISUAL GROUNDING:
   - Use natural spoken contractions (`it's`, `here's`, `that's`, `didn't`, `won't`). Avoid stiff uncontracted phrasing (`"it is not"`, `"here is the"`, `"it is easy to"`).
   - STRICTLY BAN AI transitional clichés: `"rewind the tape"`, `"budget emergencies"`, `"hidden forces emerge"`, `"chalk all of this up to"`, `"vanished fast"`, `"follow the money"`.
   - NEVER explain basic math to finance viewers (ban filler like `"meaning higher rates stacked on top of higher rates year after year"`).
   - Narration MUST ONLY reference items, categories, or headlines actually visible in THAT beat's graphic—never mention items absent from the on-screen visual.
   - Aim for at most ONE key statistic per beat, and include narrative/explanatory beats so key facts land cleanly without machine-gunning 15+ figures in 75 seconds.
7. SPOKEN-FIRST ENGLISH FOR TTS:
   - Write natural spoken English. NEVER include `=`, parentheses `()`, base-period strings like `1982-84`, or `"jump of plus X%"`.
   - Spell out single-digit counts before nouns ("four ultrasonic sensors", "two states", "three carriers") so TTS never blurs "4" with "for" or "2" with "to".
   - Mix crisp 4-8 word punchy sentences with 14-22 word analytical sentences for human rhythm.
8. SHOTLIST PACING & REAL PRIMARY-SOURCE ARTIFACTS (`4 to 7 seconds per beat`):
   - Number beat IDs sequentially starting at `b08_<short_slug>` (then `b09_...`). Use `act=act2` for this chapter's beats.
   - NEVER emit two consecutive beats with the same `shot=` type; use 1-3 `media_or_3d_hero` beats per chapter, and no shot type may fill more than 45% of the beats.
   - Alternate cleanly across these 4 shot types (`shot=`):
     - `data_chart` (a time series or comparison bars from the DATA INVENTORY)
     - `stat_callout` (brief kinetic single-figure punch from the DATA INVENTORY)
     - `editorial_clipping` (REAL primary-source artifacts only: actual regulatory filings, company earnings tables, research report pages, official statistics releases, or real documents with actual numbers — NEVER blank `■■■■` forms or fabricated CSS newspaper mockups)
     - `media_or_3d_hero` (a real photo, an editorial illustration, a Blender 3D clip, or a CUSTOM SCENE)
   - CUSTOM SCENES (2-4 per episode, never more than one per chapter, at the moments a mechanism is hardest to picture): a `media_or_3d_hero` beat with `CustomComponent: <PascalCaseName>` and `SceneBrief: <one or two sentences: what moves, in what order, synced to which spoken phrase>`. A custom scene is a bespoke animated diagram (a threshold being crossed, money flowing between parties, parts stacking into a cost), drawn with shapes and short labels — it shows NO number that is not in the DATA INVENTORY. Each scene name is used once.
9. DATA BEATS ARE BUDGETED — EVERY CHART AND STAT CARD NAMES ITS DATA:
   - Every `data_chart` and `stat_callout` beat MUST include a `Data:` line with one ref from the DATA INVENTORY (copy it exactly). Other shot types have no `Data:` line.
   - `data_chart` takes `line:` or `bars:` refs; `stat_callout` takes one `stat:` ref. Combine two time series on one chart with `line:<a> + line:<b>`.
   - Each `stat:` and `bars:` ref may be used by ONE beat in the whole episode. A `line:` series may be used by at most 2 beats, and a reuse MUST change the emphasis: `line:<id>@<label>` draws up to that label and marks it; `line:<id>@<label>..` zooms from that label to the end.
   - NEVER use a ref marked USED UP. When the inventory runs out, carry the argument with `editorial_clipping` and `media_or_3d_hero` beats instead — never invent a number or reuse a chart.
   - A `stat_callout` beat's narration MUST say its figure in digits exactly as the inventory shows it (e.g. "22.6 percent", "$4.9 billion"), and its `Source:` / `SourceURL:` / `DatasetOrDate:` MUST be that inventory item's own source.
   - Every `VisualDirection:` MUST strictly match the Channel Art Direction above.
   - Emit ONLY 1 `[CUE ...]` line per beat referencing an exact verbatim phrase from THAT beat's narration (never repeat cues from other beats).
   - Sound effects are rare: add `sfx=` to a cue ONLY on a chapter's first beat or a `Voice: key` beat (about one per chapter). Every other cue has no `sfx=`.
10. KEY LINES (optional): The opener and the final beat are always voiced with the channel's crisper premium voice. You MAY add a `Voice: key` line to at most 3 other beats in the whole episode — only the biggest reveal or turning-point lines. Most beats have no `Voice:` line.

=== REQUIRED OUTPUT FORMAT (PURE MARKDOWN, NO OUTER CODE FENCES) ===
Output ONLY clean Markdown following this exact structure:

(Output ONLY `## Beat: ...` blocks — do NOT emit a `# Title` line.)

## Beat: b08_hook | shot=media_or_3d_hero | act=act2 | pause=350ms | duration=6s
Chapter: Chapter 2 — <Short Chapter Name>
Headline: <Short Editorial Headline>
Source: <Exact Source Name from Dossier>
SourceURL: <Exact URL from Dossier>
DatasetOrDate: <Exact Dataset or Date>
VisualDirection: <Concrete 1-sentence direction strictly honoring the Channel Art Direction above>

<Spoken narration paragraph for this 4-7 second beat.>

[CUE stage=1 action=reveal sfx=impact]: <exact verbatim phrase from this beat's narration>

## Beat: b09_... | shot=data_chart | act=...
Chapter: ...
Headline: ...
Source: <the inventory item's source>
SourceURL: ...
DatasetOrDate: ...
Data: <one ref from the DATA INVENTORY, e.g. line:<series_id>>
VisualDirection: ...

## Beat: ... | shot=data_chart | act=act2 | pause=450ms | duration=7s
...


---

You are writing Chapter 3 (~125 seconds spoken (19–25 beats, ~287–325 spoken words total), part of a 7-minute documentary) for "Macro Signal" (Follow the hidden money behind the headlines.).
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
    "claim": "Motor vehicle insurance CPI rose 22.6% over 12 months to April 2024, the peak of the surge.",
    "value": "22.6",
    "unit": "percent",
    "source_name": "U.S. Bureau of Labor Statistics (BLS)",
    "source_url": "https://data.bls.gov/timeseries/CUUR0000SETE",
    "dataset_or_date": "CPI-U motor vehicle insurance, 12-month change, April 2024 (not seasonally adjusted)",
    "verified_by_code": true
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

=== DATA INVENTORY (THE ONLY NUMBERS A CHART OR STAT CARD CAN SHOW) ===
TIME SERIES (shot=data_chart):
- `line:s_primary` → Motor Vehicle Insurance CPI: 2019–2026, +52.6% total — U.S. Bureau of Labor Statistics (BLS) & Federal Reserve Economic Data (FRED)  [USED UP — do not use]
- `line:fred_cusr0000setd` → Motor Vehicle Maintenance & Repair CPI: 2019–2026, +54.0% total — Federal Reserve Economic Data (FRED)  [USED UP — do not use]
- `line:fred_cusr0000seta02` → Used Cars & Trucks CPI: 2019–2026, +29.1% total — Federal Reserve Economic Data (FRED)  [USED UP — do not use]
- `line:fred_cpiaucsl` → Overall Consumer Price Index (CPI): 2019–2026, +30.0% total — Federal Reserve Economic Data (FRED)  [used 1/2]
COMPARISON BARS (shot=data_chart):
- `bars:s_comparison` → Cumulative Change (2019–2026): Used Cars & Trucks CPI 29.1%; Overall Consumer Price Index (CPI) 30%; Motor Vehicle Insurance CPI 52.6%; Motor Vehicle Maintenance & Repair CPI 54% — U.S. Bureau of Labor Statistics & FRED (Python computed)  [USED UP — do not use]
SINGLE FIGURES (shot=stat_callout):
- `stat:f_cusr0000sete` → shows **+52.6%** (Motor Vehicle Insurance CPI rose +52.6% from 2019 to 2026 (+6.2% CAGR)) — U.S. Bureau of Labor Statistics (BLS)
- `stat:f_cusr0000setd` → shows **+54.0%** (Motor Vehicle Maintenance & Repair CPI rose +54.0% from 2019 to 2026 (+6.4% CAGR)) — Federal Reserve Economic Data (FRED)  [USED UP — do not use]
- `stat:f_cusr0000seta02` → shows **+29.1%** (Used Cars & Trucks CPI rose +29.1% from 2019 to 2026 (+3.7% CAGR)) — Federal Reserve Economic Data (FRED)  [USED UP — do not use]
- `stat:f_cpiaucsl` → shows **+30.0%** (Overall Consumer Price Index (CPI) rose +30.0% from 2019 to 2026 (+3.8% CAGR)) — Federal Reserve Economic Data (FRED)
- `stat:fact_1` → shows **55%** (Auto insurance rates climbed on average between February 2020 and late 2025/2026.) — Risk & Insurance
- `stat:fact_2` → shows **22.6%** (Motor vehicle insurance CPI rose 22.6% over 12 months to April 2024, the peak of the surge.) — U.S. Bureau of Labor Statistics (BLS)
- `stat:fact_3` → shows **14.4%** (Personal auto premiums were raised in 2023.) — Risk & Insurance
- `stat:fact_4` → shows **12.8%** (Personal auto premiums were raised in 2024.) — Risk & Insurance
- `stat:fact_5` → shows **$31,537** (The average loss per commercial auto claim escalated in 2025.) — Risk & Insurance
- `stat:mech_1` → shows **$4.9B** ($4.9 billion in underwriting losses in 2024) — Risk & Insurance
- `stat:mech_2` → shows **23.1%** (23.1% total loss frequency) — CCC Intelligent Solutions  [USED UP — do not use]
- `stat:mech_3` → shows **$274.8B–$337B** ($274.8 billion to $337 billion in excess losses) — Insurance Information Institute

ACTIVE CHAPTER ASSIGNMENT (WRITE ONLY THIS CHAPTER):
- Chapter 3: The Courtroom Multiplier (~125s)
  Key Question: How did third-party litigation funding and aggressive courtroom verdicts turn routine liability claims into billions in excess losses?
  Assigned Scope / Mechanisms: Social Inflation and Excess Losses (Triple-I): U.S. auto and general liability insurers absorbing billions in excess losses driven by litigation trends and third-party litigation funding

RESERVED FOR LATER CHAPTERS (TEASE ONLY — DO NOT SPOIL THEIR SPECIFIC STATS, CARRIER RATIOS, OR PUNCHLINES IN THIS CHAPTER):
- Chapter 4: The Commercial Capital Squeeze (~125s) — How did years of severe underwriting losses in commercial auto reshape pricing discipline across the entire property and casualty sector? [RESERVED: Commercial Auto Underwriting Losses (AM Best): severe underwriting losses and structural distress across U.S. commercial auto insurers tightening industry-wide capital and rate floors]
- Chapter 5: The Permanent Cost Floor (~30s) — Why will auto insurance premiums stay structurally elevated even after broader consumer inflation cools? [RESERVED: Single unified synthesis of the three locked-in cost floors—repair complexity, legal costs, and insurer capital—with no chapter-by-chapter recap and no repeated figures]

=== PRIOR CHAPTERS ALREADY WRITTEN (DO NOT REPEAT — CONTINUE SEAMLESSLY) ===
Chapter 1 (The Safe-Driver Contradiction) — Covered: The Renewal Bill Shock; Outpacing Everyday Inflation; Pressure One: Modern Repair Complexity; Pressure Two: Courtroom Liability; Pressure Three: Commercial Auto Losses; Vehicle Prices Cooled, Premiums Didn't
Closing beat narration: To see why those bills won't come down, we start inside the modern American body shop.

Chapter 2 (Built to Be Written Off) — Covered: A Minor Dent, A Major Bill; Repair Costs Surged 54.0%; Seven Years Without a Pullback; CCC Tracks the Body-Shop Shift; Record Total Loss Frequency; Nearly One in Four Cars Written Off
Closing beat narration: Yet twisted metal is only half the bill. What happens when a crash leaves the body shop for a courtroom?
Do NOT re-introduce the episode or re-state numbers already delivered above. Pick up directly from the prior chapter's closing bridge.

PRODUCER NOTE (MUST HONOR):
# Producer note: rebuild of episode 1

This is a rewrite of an earlier cut. Fixes an external review asked for:
- Open on the contradiction, and reach the first mechanism within 15 seconds: no title card that just repeats 52.6%.
- Say each figure once. Do not re-state $4.9 billion / $10 billion or 52.6% later "for emphasis".
- The final chapter is a 25–30 second conclusion: one synthesis of the three cost floors (repair complexity, legal costs, insurer capital), no recap of each chapter.
- The three pressures are introduced in the same order as the chapters: repairs, then courtrooms, then commercial losses.

## Finished visuals you may reuse
These images already exist. When a beat's line genuinely matches one, add a line `AssetFile: <file name>` to that beat (same shot type as listed, and copy the listed Source / SourceURL / DatasetOrDate exactly). Use each file at most once, and never bend the narration to fit an image. Beats without a matching image are fine: they get new visuals later.
- `b01_renewal_shock.mp4` (illustration/hero) — shows: The Renewal Bill Shock. Warm daylight editorial studio photograph on `#F4F1EA` warm paper desk showing car keys beside a crisp, legible redacted state Department of Insurance / SERFF rate-increa | Source: U.S. Bureau of Labor Statistics (BLS) | SourceURL: https://data.bls.gov/timeseries/CUSR0000SETE | DatasetOrDate: BLS CUSR0000SETE (2019-01 to 2026-10)
- `b04_annual_climb.png` (clipping) — shows: A 6.2% Yearly Pace. Archival print-editorial clipping of the BLS Consumer Price Index series table on `#EAE4D7` newsprint with subtle paper grain, `#1A1918` `IBM Plex Mono` figures showing t | Source: U.S. Bureau of Labor Statistics (BLS) | SourceURL: https://data.bls.gov/timeseries/CUSR0000SETE | DatasetOrDate: BLS CUSR0000SETE (2019-01 to 2026-10)
- `b07_bridge_bodyshop.png` (illustration/hero) — shows: Inside the Modern Body Shop. Archival `#1A1918` ink technical cutaway illustration of a modern sedan front bumper and aluminum body panels on `#F4F1EA` warm paper with `#C62E24` crimson callout lines | Source: CCC Intelligent Solutions | SourceURL: https://ir.cccis.com/news-releases/news-release-details/ccc-crash-course-2026-report-finds-higher-severity-and-record | DatasetOrDate: 2026
- `b08_body_shop_opener.png` (clipping) — shows: A Minor Dent, A Major Bill. Primary-source **CCC Crash Course 2026 Report** data page on `#EAE4D7` paper over `#F4F1EA` warm paper showing the `+54.0%` FRED Motor Vehicle Maintenance & Repair CPI cl | Source: CCC Intelligent Solutions | SourceURL: https://ir.cccis.com/news-releases/news-release-details/ccc-crash-course-2026-report-finds-higher-severity-and-record | DatasetOrDate: 2026
- `b10_one_in_four.png` (clipping) — shows: Nearly One in Four Cars Written Off. Tactile newsprint clipping of the CCC Crash Course 2026 Report laid over #EAE4D7 paper on a #F4F1EA background, with Total Loss Frequency 23.1% underlined in #C62E24 crim | Source: CCC Intelligent Solutions | SourceURL: https://ir.cccis.com/news-releases/news-release-details/ccc-crash-course-2026-report-finds-higher-severity-and-record | DatasetOrDate: 2026
- `b11_old_steel_bumpers.png` (illustration/hero) — shows: When Steel Could Be Hammered Straight. Print-editorial technical drafting illustration in #1A1918 archival ink on warm #F4F1EA paper depicting a classic stamped-steel bumper assembly with simple bolt points ac | Source: CCC Intelligent Solutions | SourceURL: https://ir.cccis.com/news-releases/news-release-details/ccc-crash-course-2026-report-finds-higher-severity-and-record | DatasetOrDate: 2026
- `b19_total_loss_threshold.png` (clipping) — shows: Crossing the Total-Loss Threshold. Tactile clipping from the CCC Crash Course 2026 Report on #EAE4D7 paper showing a dashed #1A1918 Total-Loss Threshold rule crossed by a rising #C62E24 repair cost bar. | Source: CCC Intelligent Solutions | SourceURL: https://ir.cccis.com/news-releases/news-release-details/ccc-crash-course-2026-report-finds-higher-severity-and-record | DatasetOrDate: 2026
- `b21_loss_severity.png` (clipping) — shows: Totaled Cars Drive Up Loss Severity. Primary-source clipping from the CCC Crash Course 2026 Report on #EAE4D7 paper over #F4F1EA background with Higher Severity highlighted in #B87314 ochre ink alongside #1A | Source: CCC Intelligent Solutions | SourceURL: https://ir.cccis.com/news-releases/news-release-details/ccc-crash-course-2026-report-finds-higher-severity-and-record | DatasetOrDate: 2026
- `b23_bridge_courtroom.png` (clipping) — shows: From the Body Shop to the Courtroom. Archival #EAE4D7 clipping of the Insurance Information Institute report headline Rising Litigation Adds Pressure to Auto Liability Costs laid on warm #F4F1EA paper with a | Source: Insurance Information Institute | SourceURL: https://www.iii.org/blog/rising-litigation-adds-pressure-to-auto-liability-costs | DatasetOrDate: 2016 through 2025
- `b24_courtroom_shift.png` (illustration/hero) — shows: Inside the Auto Liability Courtroom. Warm paper `#F4F1EA` editorial ink `#1A1918` illustration of a civil courtroom bench and legal docket on `#EAE4D7` textured stock, accented with `#C62E24` crimson rules, | Source: Insurance Information Institute | SourceURL: https://www.iii.org/blog/rising-litigation-adds-pressure-to-auto-liability-costs | DatasetOrDate: 2016 through 2025
- `b25_social_inflation.png` (clipping) — shows: Triple-I Flags Social Inflation. Tactile print clipping of the Insurance Information Institute report "Rising Litigation Adds Pressure to Auto Liability Costs" on `#EAE4D7` paper over `#F4F1EA` backgroun | Source: Insurance Information Institute | SourceURL: https://www.iii.org/blog/rising-litigation-adds-pressure-to-auto-liability-costs | DatasetOrDate: 2016 through 2025
- `b28_excess_defined.png` (clipping) — shows: Beyond Normal Economic Inflation. Annotated `#EAE4D7` excerpt from Triple-I's auto liability report mounted on `#F4F1EA` paper, featuring a `#1A1918` ink callout defining excess losses above baseline infl | Source: Insurance Information Institute | SourceURL: https://www.iii.org/blog/rising-litigation-adds-pressure-to-auto-liability-costs | DatasetOrDate: 2016 through 2025
- `b29_litigation_funding.png` (illustration/hero) — shows: Third-Party Litigation Funding Enters. Archival ink `#1A1918` cutaway diagram on warm `#F4F1EA` paper illustrating outside investor capital flowing into a legal case folder on `#EAE4D7` stock, accented with `# | Source: Insurance Information Institute | SourceURL: https://www.iii.org/blog/rising-litigation-adds-pressure-to-auto-liability-costs | DatasetOrDate: 2016 through 2025
- `b30_liability_swell.png` (clipping) — shows: Longer Fights, Larger Liability Claims. Primary-source print clipping from the Insurance Information Institute report on `#EAE4D7` stock over `#F4F1EA` paper, underlining auto liability pressure and litigation | Source: Insurance Information Institute | SourceURL: https://www.iii.org/blog/rising-litigation-adds-pressure-to-auto-liability-costs | DatasetOrDate: 2016 through 2025
- `b34_april_2024_peak.png` (clipping) — shows: Annualized Spikes Hit 22.6% in April 2024. Tactile print clipping from Captive.com mounted on `#EAE4D7` archival paper over `#F4F1EA` background, circling the `22.6%` April 2024 annualized rate spike in crimson `# | Source: U.S. Bureau of Labor Statistics (BLS) | SourceURL: https://data.bls.gov/timeseries/CUUR0000SETE | DatasetOrDate: CPI-U motor vehicle insurance, 12-month change, April 2024 (not seasonally adjusted)
- `b37_dual_squeeze.png` (clipping) — shows: Repair Bills Meet Courtroom Severity. Paired `#EAE4D7` editorial report clippings on `#F4F1EA` warm paper contrasting "Physical Repair Complexity" in `#B87314` ochre beside "Auto Liability Litigation" in `#C6 | Source: Insurance Information Institute | SourceURL: https://www.iii.org/blog/rising-litigation-adds-pressure-to-auto-liability-costs | DatasetOrDate: 2016 through 2025
- `b40_commercial_bleed.png` (illustration/hero) — shows: Commercial Fleets Under Pressure. Daylight editorial illustration on `#F4F1EA` warm paper with subtle paper grain showing a line of commercial delivery vans and box trucks drafted in `#1A1918` archival in | Source: Risk & Insurance | SourceURL: https://riskandinsurance.com/commercial-auto-underwriting-results-show-signs-of-long-awaited-improvement-am-best/ | DatasetOrDate: 2024
- `b42_multi_year_deficit.png` (clipping) — shows: Cumulative Losses Top $10 Billion. Primary-source Captive.com industry report clipping resting on `#EAE4D7` tactile paper over `#F4F1EA` background, with the actual "$10 billion" cumulative commercial auto | Source: Captive.com | SourceURL: https://www.captive.com/news/us-commercial-auto-insurers-struggle-as-losses-top-10-billion | DatasetOrDate: 2025
- `b45_commercial_stackup.png` (clipping) — shows: AM Best Commercial Auto Review. Primary-source AM Best Commercial Auto Segment Financial Table on `#EAE4D7` paper over `#F4F1EA` background showing the verified `$31,537` average commercial auto claim ( | Source: Risk & Insurance | SourceURL: https://riskandinsurance.com/commercial-auto-underwriting-results-show-signs-of-long-awaited-improvement-am-best/ | DatasetOrDate: 2025-2026
- `b46_contagion_to_personal.png` (illustration/hero) — shows: Losses Spill Into Personal Policies. Print-editorial archival cutaway illustration on `#F4F1EA` warm paper in `#1A1918` ink showing commercial fleet underwriting folders feeding into personal auto renewal en | Source: Risk & Insurance | SourceURL: https://riskandinsurance.com/commercial-auto-underwriting-results-show-signs-of-long-awaited-improvement-am-best/ | DatasetOrDate: 2025-2026
- `b47_capital_pool.png` (clipping) — shows: Shared P&C Capital Allocation. Primary-source P&C Statutory Financial Statement / Policyholder Surplus Table on `#EAE4D7` paper over `#F4F1EA` background showing the `$4.9B` `2024` commercial auto unde | Source: Risk & Insurance | SourceURL: https://riskandinsurance.com/commercial-auto-underwriting-results-show-signs-of-long-awaited-improvement-am-best/ | DatasetOrDate: 2025-2026
- `b49_long_awaited_turn.png` (clipping) — shows: Early Signs of Stabilization. Primary-source AM Best Multi-Year Commercial Auto Underwriting Table on `#EAE4D7` paper over `#F4F1EA` background contrasting cumulative losses above `$10B` with AM Best' | Source: Risk & Insurance | SourceURL: https://riskandinsurance.com/commercial-auto-underwriting-results-show-signs-of-long-awaited-improvement-am-best/ | DatasetOrDate: 2025-2026
- `b56_sticky_shop_floor.png` (clipping) — shows: Sticky Labor and Parts Costs. Side-by-side print clipping on `#EAE4D7` paper over `#F4F1EA` warm background contrasting cooled Used Cars CPI listings in `#1D4ED8` highlight blue against locked-in shop | Source: Federal Reserve Economic Data (FRED) | SourceURL: https://fred.stlouisfed.org/series/CUSR0000SETD | DatasetOrDate: FRED CUSR0000SETA02 & CUSR0000SETD (2019-01-01 to 2026-10-01)
- `b58_two_forces_locked.png` (illustration/hero) — shows: Physical Complexity Meets Legal Inflation. Archival `#1A1918` ink cutaway editorial illustration on `#F4F1EA` warm paper pairing aluminum body panels and bonding seams with a courtroom gavel, accented in `#B87314` | Source: CCC Intelligent Solutions | SourceURL: https://ir.cccis.com/news-releases/news-release-details/ccc-crash-course-2026-report-finds-higher-severity-and-record | DatasetOrDate: 2026
- `b62_litigation_pressure.png` (clipping) — shows: Legal Inflation Keeps Climbing. Excerpted Insurance Information Institute report page mounted on `#EAE4D7` warm paper with `#1A1918` ink margin notes highlighting third-party litigation funding and auto | Source: Insurance Information Institute | SourceURL: https://www.iii.org/blog/rising-litigation-adds-pressure-to-auto-liability-costs | DatasetOrDate: 2016 through 2025
- `b67_household_squeeze.png` (illustration/hero) — shows: A Permanent Household Budget Burden. Warm daylight editorial photograph on `#F4F1EA` tones of a driver holding a paper auto policy renewal beside car keys on a wooden kitchen table, framed with `#CFC8B8` pri | Source: U.S. Bureau of Labor Statistics (BLS) & Federal Reserve Economic Data (FRED) | SourceURL: https://data.bls.gov/timeseries/CUSR0000SETE | DatasetOrDate: BLS CUSR0000SETE (2019-01 to 2026-10); FRED CUSR0000SETD (2019-01-01 to 2026-10-01)

=== NON-NEGOTIABLE DOCUMENTARY WRITING RULES ===
1. OPENING HOOK (Sentence 1, max ~14 words): The first sentence must open a loop the viewer needs closed: a contradiction ("X should be cheaper. It isn't."), a surprising number set against what people expect, or a sharp question the video answers. Make it concrete (a real number from the dossier, a named thing, a real place), never a scene-setting instruction: NO "Open your…", "Imagine…", "Picture this…", "Have you ever…", "Look at…", "In today's world…". Sentence 2 may raise the stakes; the payoff waits until the video explains it. NEVER use abstract AI throat-clearing: "household ledgers", "macroeconomic baselines", "shifted dramatically upward", "sharp shock", "stark trajectory", "cost structure fractured", "unprecedented pace", "welcome back", "let's dive in".
2. STRICT CHAPTER SCOPE & NO REPETITIVE PADDING (NO SPOILERS FOR CHAPTERS 4–5): Stay strictly inside Chapter 3's assigned arc (The Courtroom Multiplier). Stay crisp and information-dense inside Chapter 3 (~125s). Do NOT dump stats, carrier combined ratios, or underwriting turnarounds reserved for later chapters inside Chapter 1! In your closing bridge beat, TEASE the upcoming chapters' questions without giving away their numbers or punchlines.
3. STRICT PER-BEAT PROVENANCE & ZERO INVENTED NUMBERS: Every single beat MUST cite its OWN exact `Source:`, `SourceURL:`, and `DatasetOrDate:` from the dossier above. NEVER attribute an industry study or a company's figure to a government statistics agency (or vice versa)! NEVER invent any dollar figure, percentage, carrier loss, or study not in the Grounded Dossier above.
4. PLAIN-ENGLISH JARGON TRANSLATION: Whenever you introduce a technical finance, insurance, or macro term (such as "CAGR", "basis points", or an industry ratio), immediately translate it into plain English in one short phrase on first use (e.g., "a 103 percent ratio—meaning it paid out a dollar and three cents for every dollar it took in").
5. EXPLICIT TIME CUES ON YEAR SHIFTS: Keep chronology crystal clear. Whenever narration shifts backward or forward in time (e.g., jumping from 2024 data back to 2023 figures, or from 2020 to 2026), state the explicit year aloud in that sentence ("Back in 2023...", "By early 2024...") so listeners never lose track of the timeline.
6. ANTI-LLM NATURAL VOICE, BREATHING ROOM & VISUAL GROUNDING:
   - Use natural spoken contractions (`it's`, `here's`, `that's`, `didn't`, `won't`). Avoid stiff uncontracted phrasing (`"it is not"`, `"here is the"`, `"it is easy to"`).
   - STRICTLY BAN AI transitional clichés: `"rewind the tape"`, `"budget emergencies"`, `"hidden forces emerge"`, `"chalk all of this up to"`, `"vanished fast"`, `"follow the money"`.
   - NEVER explain basic math to finance viewers (ban filler like `"meaning higher rates stacked on top of higher rates year after year"`).
   - Narration MUST ONLY reference items, categories, or headlines actually visible in THAT beat's graphic—never mention items absent from the on-screen visual.
   - Aim for at most ONE key statistic per beat, and include narrative/explanatory beats so key facts land cleanly without machine-gunning 15+ figures in 75 seconds.
7. SPOKEN-FIRST ENGLISH FOR TTS:
   - Write natural spoken English. NEVER include `=`, parentheses `()`, base-period strings like `1982-84`, or `"jump of plus X%"`.
   - Spell out single-digit counts before nouns ("four ultrasonic sensors", "two states", "three carriers") so TTS never blurs "4" with "for" or "2" with "to".
   - Mix crisp 4-8 word punchy sentences with 14-22 word analytical sentences for human rhythm.
8. SHOTLIST PACING & REAL PRIMARY-SOURCE ARTIFACTS (`4 to 7 seconds per beat`):
   - Number beat IDs sequentially starting at `b27_<short_slug>` (then `b28_...`). Use `act=act2` for this chapter's beats.
   - NEVER emit two consecutive beats with the same `shot=` type; use 1-3 `media_or_3d_hero` beats per chapter, and no shot type may fill more than 45% of the beats.
   - Alternate cleanly across these 4 shot types (`shot=`):
     - `data_chart` (a time series or comparison bars from the DATA INVENTORY)
     - `stat_callout` (brief kinetic single-figure punch from the DATA INVENTORY)
     - `editorial_clipping` (REAL primary-source artifacts only: actual regulatory filings, company earnings tables, research report pages, official statistics releases, or real documents with actual numbers — NEVER blank `■■■■` forms or fabricated CSS newspaper mockups)
     - `media_or_3d_hero` (a real photo, an editorial illustration, a Blender 3D clip, or a CUSTOM SCENE)
   - CUSTOM SCENES (2-4 per episode, never more than one per chapter, at the moments a mechanism is hardest to picture): a `media_or_3d_hero` beat with `CustomComponent: <PascalCaseName>` and `SceneBrief: <one or two sentences: what moves, in what order, synced to which spoken phrase>`. A custom scene is a bespoke animated diagram (a threshold being crossed, money flowing between parties, parts stacking into a cost), drawn with shapes and short labels — it shows NO number that is not in the DATA INVENTORY. Each scene name is used once.
9. DATA BEATS ARE BUDGETED — EVERY CHART AND STAT CARD NAMES ITS DATA:
   - Every `data_chart` and `stat_callout` beat MUST include a `Data:` line with one ref from the DATA INVENTORY (copy it exactly). Other shot types have no `Data:` line.
   - `data_chart` takes `line:` or `bars:` refs; `stat_callout` takes one `stat:` ref. Combine two time series on one chart with `line:<a> + line:<b>`.
   - Each `stat:` and `bars:` ref may be used by ONE beat in the whole episode. A `line:` series may be used by at most 2 beats, and a reuse MUST change the emphasis: `line:<id>@<label>` draws up to that label and marks it; `line:<id>@<label>..` zooms from that label to the end.
   - NEVER use a ref marked USED UP. When the inventory runs out, carry the argument with `editorial_clipping` and `media_or_3d_hero` beats instead — never invent a number or reuse a chart.
   - A `stat_callout` beat's narration MUST say its figure in digits exactly as the inventory shows it (e.g. "22.6 percent", "$4.9 billion"), and its `Source:` / `SourceURL:` / `DatasetOrDate:` MUST be that inventory item's own source.
   - Every `VisualDirection:` MUST strictly match the Channel Art Direction above.
   - Emit ONLY 1 `[CUE ...]` line per beat referencing an exact verbatim phrase from THAT beat's narration (never repeat cues from other beats).
   - Sound effects are rare: add `sfx=` to a cue ONLY on a chapter's first beat or a `Voice: key` beat (about one per chapter). Every other cue has no `sfx=`.
10. KEY LINES (optional): The opener and the final beat are always voiced with the channel's crisper premium voice. You MAY add a `Voice: key` line to at most 3 other beats in the whole episode — only the biggest reveal or turning-point lines. Most beats have no `Voice:` line.

=== REQUIRED OUTPUT FORMAT (PURE MARKDOWN, NO OUTER CODE FENCES) ===
Output ONLY clean Markdown following this exact structure:

(Output ONLY `## Beat: ...` blocks — do NOT emit a `# Title` line.)

## Beat: b27_hook | shot=media_or_3d_hero | act=act2 | pause=350ms | duration=6s
Chapter: Chapter 3 — <Short Chapter Name>
Headline: <Short Editorial Headline>
Source: <Exact Source Name from Dossier>
SourceURL: <Exact URL from Dossier>
DatasetOrDate: <Exact Dataset or Date>
VisualDirection: <Concrete 1-sentence direction strictly honoring the Channel Art Direction above>

<Spoken narration paragraph for this 4-7 second beat.>

[CUE stage=1 action=reveal sfx=impact]: <exact verbatim phrase from this beat's narration>

## Beat: b28_... | shot=data_chart | act=...
Chapter: ...
Headline: ...
Source: <the inventory item's source>
SourceURL: ...
DatasetOrDate: ...
Data: <one ref from the DATA INVENTORY, e.g. line:<series_id>>
VisualDirection: ...

## Beat: ... | shot=data_chart | act=act2 | pause=450ms | duration=7s
...


---

You are writing Chapter 4 (~125 seconds spoken (19–25 beats, ~287–325 spoken words total), part of a 7-minute documentary) for "Macro Signal" (Follow the hidden money behind the headlines.).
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
    "claim": "Motor vehicle insurance CPI rose 22.6% over 12 months to April 2024, the peak of the surge.",
    "value": "22.6",
    "unit": "percent",
    "source_name": "U.S. Bureau of Labor Statistics (BLS)",
    "source_url": "https://data.bls.gov/timeseries/CUUR0000SETE",
    "dataset_or_date": "CPI-U motor vehicle insurance, 12-month change, April 2024 (not seasonally adjusted)",
    "verified_by_code": true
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

=== DATA INVENTORY (THE ONLY NUMBERS A CHART OR STAT CARD CAN SHOW) ===
TIME SERIES (shot=data_chart):
- `line:s_primary` → Motor Vehicle Insurance CPI: 2019–2026, +52.6% total — U.S. Bureau of Labor Statistics (BLS) & Federal Reserve Economic Data (FRED)  [USED UP — do not use]
- `line:fred_cusr0000setd` → Motor Vehicle Maintenance & Repair CPI: 2019–2026, +54.0% total — Federal Reserve Economic Data (FRED)  [USED UP — do not use]
- `line:fred_cusr0000seta02` → Used Cars & Trucks CPI: 2019–2026, +29.1% total — Federal Reserve Economic Data (FRED)  [USED UP — do not use]
- `line:fred_cpiaucsl` → Overall Consumer Price Index (CPI): 2019–2026, +30.0% total — Federal Reserve Economic Data (FRED)  [USED UP — do not use]
COMPARISON BARS (shot=data_chart):
- `bars:s_comparison` → Cumulative Change (2019–2026): Used Cars & Trucks CPI 29.1%; Overall Consumer Price Index (CPI) 30%; Motor Vehicle Insurance CPI 52.6%; Motor Vehicle Maintenance & Repair CPI 54% — U.S. Bureau of Labor Statistics & FRED (Python computed)  [USED UP — do not use]
SINGLE FIGURES (shot=stat_callout):
- `stat:f_cusr0000sete` → shows **+52.6%** (Motor Vehicle Insurance CPI rose +52.6% from 2019 to 2026 (+6.2% CAGR)) — U.S. Bureau of Labor Statistics (BLS)
- `stat:f_cusr0000setd` → shows **+54.0%** (Motor Vehicle Maintenance & Repair CPI rose +54.0% from 2019 to 2026 (+6.4% CAGR)) — Federal Reserve Economic Data (FRED)  [USED UP — do not use]
- `stat:f_cusr0000seta02` → shows **+29.1%** (Used Cars & Trucks CPI rose +29.1% from 2019 to 2026 (+3.7% CAGR)) — Federal Reserve Economic Data (FRED)  [USED UP — do not use]
- `stat:f_cpiaucsl` → shows **+30.0%** (Overall Consumer Price Index (CPI) rose +30.0% from 2019 to 2026 (+3.8% CAGR)) — Federal Reserve Economic Data (FRED)
- `stat:fact_1` → shows **55%** (Auto insurance rates climbed on average between February 2020 and late 2025/2026.) — Risk & Insurance  [USED UP — do not use]
- `stat:fact_2` → shows **22.6%** (Motor vehicle insurance CPI rose 22.6% over 12 months to April 2024, the peak of the surge.) — U.S. Bureau of Labor Statistics (BLS)  [USED UP — do not use]
- `stat:fact_3` → shows **14.4%** (Personal auto premiums were raised in 2023.) — Risk & Insurance  [USED UP — do not use]
- `stat:fact_4` → shows **12.8%** (Personal auto premiums were raised in 2024.) — Risk & Insurance  [USED UP — do not use]
- `stat:fact_5` → shows **$31,537** (The average loss per commercial auto claim escalated in 2025.) — Risk & Insurance
- `stat:mech_1` → shows **$4.9B** ($4.9 billion in underwriting losses in 2024) — Risk & Insurance
- `stat:mech_2` → shows **23.1%** (23.1% total loss frequency) — CCC Intelligent Solutions  [USED UP — do not use]
- `stat:mech_3` → shows **$274.8B–$337B** ($274.8 billion to $337 billion in excess losses) — Insurance Information Institute  [USED UP — do not use]

ACTIVE CHAPTER ASSIGNMENT (WRITE ONLY THIS CHAPTER):
- Chapter 4: The Commercial Capital Squeeze (~125s)
  Key Question: How did years of severe underwriting losses in commercial auto reshape pricing discipline across the entire property and casualty sector?
  Assigned Scope / Mechanisms: Commercial Auto Underwriting Losses (AM Best): severe underwriting losses and structural distress across U.S. commercial auto insurers tightening industry-wide capital and rate floors

RESERVED FOR LATER CHAPTERS (TEASE ONLY — DO NOT SPOIL THEIR SPECIFIC STATS, CARRIER RATIOS, OR PUNCHLINES IN THIS CHAPTER):
- Chapter 5: The Permanent Cost Floor (~30s) — Why will auto insurance premiums stay structurally elevated even after broader consumer inflation cools? [RESERVED: Single unified synthesis of the three locked-in cost floors—repair complexity, legal costs, and insurer capital—with no chapter-by-chapter recap and no repeated figures]

=== PRIOR CHAPTERS ALREADY WRITTEN (DO NOT REPEAT — CONTINUE SEAMLESSLY) ===
Chapter 1 (The Safe-Driver Contradiction) — Covered: The Renewal Bill Shock; Outpacing Everyday Inflation; Pressure One: Modern Repair Complexity; Pressure Two: Courtroom Liability; Pressure Three: Commercial Auto Losses; Vehicle Prices Cooled, Premiums Didn't
Closing beat narration: To see why those bills won't come down, we start inside the modern American body shop.

Chapter 2 (Built to Be Written Off) — Covered: A Minor Dent, A Major Bill; Repair Costs Surged 54.0%; Seven Years Without a Pullback; CCC Tracks the Body-Shop Shift; Record Total Loss Frequency; Nearly One in Four Cars Written Off
Closing beat narration: Yet twisted metal is only half the bill. What happens when a crash leaves the body shop for a courtroom?

Chapter 3 (The Courtroom Multiplier) — Covered: Inside the Auto Liability Courtroom; Triple-I Flags Social Inflation; Billions in Excess Liability Losses; Beyond Normal Economic Inflation; Everyday Inflation Cooled After 2022; Third-Party Litigation Funding Enters
Closing beat narration: When heavy commercial trucking and fleet insurers bleed capital for years, why do everyday drivers pay too?
Do NOT re-introduce the episode or re-state numbers already delivered above. Pick up directly from the prior chapter's closing bridge.

PRODUCER NOTE (MUST HONOR):
# Producer note: rebuild of episode 1

This is a rewrite of an earlier cut. Fixes an external review asked for:
- Open on the contradiction, and reach the first mechanism within 15 seconds: no title card that just repeats 52.6%.
- Say each figure once. Do not re-state $4.9 billion / $10 billion or 52.6% later "for emphasis".
- The final chapter is a 25–30 second conclusion: one synthesis of the three cost floors (repair complexity, legal costs, insurer capital), no recap of each chapter.
- The three pressures are introduced in the same order as the chapters: repairs, then courtrooms, then commercial losses.

## Finished visuals you may reuse
These images already exist. When a beat's line genuinely matches one, add a line `AssetFile: <file name>` to that beat (same shot type as listed, and copy the listed Source / SourceURL / DatasetOrDate exactly). Use each file at most once, and never bend the narration to fit an image. Beats without a matching image are fine: they get new visuals later.
- `b01_renewal_shock.mp4` (illustration/hero) — shows: The Renewal Bill Shock. Warm daylight editorial studio photograph on `#F4F1EA` warm paper desk showing car keys beside a crisp, legible redacted state Department of Insurance / SERFF rate-increa | Source: U.S. Bureau of Labor Statistics (BLS) | SourceURL: https://data.bls.gov/timeseries/CUSR0000SETE | DatasetOrDate: BLS CUSR0000SETE (2019-01 to 2026-10)
- `b04_annual_climb.png` (clipping) — shows: A 6.2% Yearly Pace. Archival print-editorial clipping of the BLS Consumer Price Index series table on `#EAE4D7` newsprint with subtle paper grain, `#1A1918` `IBM Plex Mono` figures showing t | Source: U.S. Bureau of Labor Statistics (BLS) | SourceURL: https://data.bls.gov/timeseries/CUSR0000SETE | DatasetOrDate: BLS CUSR0000SETE (2019-01 to 2026-10)
- `b07_bridge_bodyshop.png` (illustration/hero) — shows: Inside the Modern Body Shop. Archival `#1A1918` ink technical cutaway illustration of a modern sedan front bumper and aluminum body panels on `#F4F1EA` warm paper with `#C62E24` crimson callout lines | Source: CCC Intelligent Solutions | SourceURL: https://ir.cccis.com/news-releases/news-release-details/ccc-crash-course-2026-report-finds-higher-severity-and-record | DatasetOrDate: 2026
- `b08_body_shop_opener.png` (clipping) — shows: A Minor Dent, A Major Bill. Primary-source **CCC Crash Course 2026 Report** data page on `#EAE4D7` paper over `#F4F1EA` warm paper showing the `+54.0%` FRED Motor Vehicle Maintenance & Repair CPI cl | Source: CCC Intelligent Solutions | SourceURL: https://ir.cccis.com/news-releases/news-release-details/ccc-crash-course-2026-report-finds-higher-severity-and-record | DatasetOrDate: 2026
- `b10_one_in_four.png` (clipping) — shows: Nearly One in Four Cars Written Off. Tactile newsprint clipping of the CCC Crash Course 2026 Report laid over #EAE4D7 paper on a #F4F1EA background, with Total Loss Frequency 23.1% underlined in #C62E24 crim | Source: CCC Intelligent Solutions | SourceURL: https://ir.cccis.com/news-releases/news-release-details/ccc-crash-course-2026-report-finds-higher-severity-and-record | DatasetOrDate: 2026
- `b11_old_steel_bumpers.png` (illustration/hero) — shows: When Steel Could Be Hammered Straight. Print-editorial technical drafting illustration in #1A1918 archival ink on warm #F4F1EA paper depicting a classic stamped-steel bumper assembly with simple bolt points ac | Source: CCC Intelligent Solutions | SourceURL: https://ir.cccis.com/news-releases/news-release-details/ccc-crash-course-2026-report-finds-higher-severity-and-record | DatasetOrDate: 2026
- `b19_total_loss_threshold.png` (clipping) — shows: Crossing the Total-Loss Threshold. Tactile clipping from the CCC Crash Course 2026 Report on #EAE4D7 paper showing a dashed #1A1918 Total-Loss Threshold rule crossed by a rising #C62E24 repair cost bar. | Source: CCC Intelligent Solutions | SourceURL: https://ir.cccis.com/news-releases/news-release-details/ccc-crash-course-2026-report-finds-higher-severity-and-record | DatasetOrDate: 2026
- `b21_loss_severity.png` (clipping) — shows: Totaled Cars Drive Up Loss Severity. Primary-source clipping from the CCC Crash Course 2026 Report on #EAE4D7 paper over #F4F1EA background with Higher Severity highlighted in #B87314 ochre ink alongside #1A | Source: CCC Intelligent Solutions | SourceURL: https://ir.cccis.com/news-releases/news-release-details/ccc-crash-course-2026-report-finds-higher-severity-and-record | DatasetOrDate: 2026
- `b23_bridge_courtroom.png` (clipping) — shows: From the Body Shop to the Courtroom. Archival #EAE4D7 clipping of the Insurance Information Institute report headline Rising Litigation Adds Pressure to Auto Liability Costs laid on warm #F4F1EA paper with a | Source: Insurance Information Institute | SourceURL: https://www.iii.org/blog/rising-litigation-adds-pressure-to-auto-liability-costs | DatasetOrDate: 2016 through 2025
- `b24_courtroom_shift.png` (illustration/hero) — shows: Inside the Auto Liability Courtroom. Warm paper `#F4F1EA` editorial ink `#1A1918` illustration of a civil courtroom bench and legal docket on `#EAE4D7` textured stock, accented with `#C62E24` crimson rules, | Source: Insurance Information Institute | SourceURL: https://www.iii.org/blog/rising-litigation-adds-pressure-to-auto-liability-costs | DatasetOrDate: 2016 through 2025
- `b25_social_inflation.png` (clipping) — shows: Triple-I Flags Social Inflation. Tactile print clipping of the Insurance Information Institute report "Rising Litigation Adds Pressure to Auto Liability Costs" on `#EAE4D7` paper over `#F4F1EA` backgroun | Source: Insurance Information Institute | SourceURL: https://www.iii.org/blog/rising-litigation-adds-pressure-to-auto-liability-costs | DatasetOrDate: 2016 through 2025
- `b28_excess_defined.png` (clipping) — shows: Beyond Normal Economic Inflation. Annotated `#EAE4D7` excerpt from Triple-I's auto liability report mounted on `#F4F1EA` paper, featuring a `#1A1918` ink callout defining excess losses above baseline infl | Source: Insurance Information Institute | SourceURL: https://www.iii.org/blog/rising-litigation-adds-pressure-to-auto-liability-costs | DatasetOrDate: 2016 through 2025
- `b29_litigation_funding.png` (illustration/hero) — shows: Third-Party Litigation Funding Enters. Archival ink `#1A1918` cutaway diagram on warm `#F4F1EA` paper illustrating outside investor capital flowing into a legal case folder on `#EAE4D7` stock, accented with `# | Source: Insurance Information Institute | SourceURL: https://www.iii.org/blog/rising-litigation-adds-pressure-to-auto-liability-costs | DatasetOrDate: 2016 through 2025
- `b30_liability_swell.png` (clipping) — shows: Longer Fights, Larger Liability Claims. Primary-source print clipping from the Insurance Information Institute report on `#EAE4D7` stock over `#F4F1EA` paper, underlining auto liability pressure and litigation | Source: Insurance Information Institute | SourceURL: https://www.iii.org/blog/rising-litigation-adds-pressure-to-auto-liability-costs | DatasetOrDate: 2016 through 2025
- `b34_april_2024_peak.png` (clipping) — shows: Annualized Spikes Hit 22.6% in April 2024. Tactile print clipping from Captive.com mounted on `#EAE4D7` archival paper over `#F4F1EA` background, circling the `22.6%` April 2024 annualized rate spike in crimson `# | Source: U.S. Bureau of Labor Statistics (BLS) | SourceURL: https://data.bls.gov/timeseries/CUUR0000SETE | DatasetOrDate: CPI-U motor vehicle insurance, 12-month change, April 2024 (not seasonally adjusted)
- `b37_dual_squeeze.png` (clipping) — shows: Repair Bills Meet Courtroom Severity. Paired `#EAE4D7` editorial report clippings on `#F4F1EA` warm paper contrasting "Physical Repair Complexity" in `#B87314` ochre beside "Auto Liability Litigation" in `#C6 | Source: Insurance Information Institute | SourceURL: https://www.iii.org/blog/rising-litigation-adds-pressure-to-auto-liability-costs | DatasetOrDate: 2016 through 2025
- `b40_commercial_bleed.png` (illustration/hero) — shows: Commercial Fleets Under Pressure. Daylight editorial illustration on `#F4F1EA` warm paper with subtle paper grain showing a line of commercial delivery vans and box trucks drafted in `#1A1918` archival in | Source: Risk & Insurance | SourceURL: https://riskandinsurance.com/commercial-auto-underwriting-results-show-signs-of-long-awaited-improvement-am-best/ | DatasetOrDate: 2024
- `b42_multi_year_deficit.png` (clipping) — shows: Cumulative Losses Top $10 Billion. Primary-source Captive.com industry report clipping resting on `#EAE4D7` tactile paper over `#F4F1EA` background, with the actual "$10 billion" cumulative commercial auto | Source: Captive.com | SourceURL: https://www.captive.com/news/us-commercial-auto-insurers-struggle-as-losses-top-10-billion | DatasetOrDate: 2025
- `b45_commercial_stackup.png` (clipping) — shows: AM Best Commercial Auto Review. Primary-source AM Best Commercial Auto Segment Financial Table on `#EAE4D7` paper over `#F4F1EA` background showing the verified `$31,537` average commercial auto claim ( | Source: Risk & Insurance | SourceURL: https://riskandinsurance.com/commercial-auto-underwriting-results-show-signs-of-long-awaited-improvement-am-best/ | DatasetOrDate: 2025-2026
- `b46_contagion_to_personal.png` (illustration/hero) — shows: Losses Spill Into Personal Policies. Print-editorial archival cutaway illustration on `#F4F1EA` warm paper in `#1A1918` ink showing commercial fleet underwriting folders feeding into personal auto renewal en | Source: Risk & Insurance | SourceURL: https://riskandinsurance.com/commercial-auto-underwriting-results-show-signs-of-long-awaited-improvement-am-best/ | DatasetOrDate: 2025-2026
- `b47_capital_pool.png` (clipping) — shows: Shared P&C Capital Allocation. Primary-source P&C Statutory Financial Statement / Policyholder Surplus Table on `#EAE4D7` paper over `#F4F1EA` background showing the `$4.9B` `2024` commercial auto unde | Source: Risk & Insurance | SourceURL: https://riskandinsurance.com/commercial-auto-underwriting-results-show-signs-of-long-awaited-improvement-am-best/ | DatasetOrDate: 2025-2026
- `b49_long_awaited_turn.png` (clipping) — shows: Early Signs of Stabilization. Primary-source AM Best Multi-Year Commercial Auto Underwriting Table on `#EAE4D7` paper over `#F4F1EA` background contrasting cumulative losses above `$10B` with AM Best' | Source: Risk & Insurance | SourceURL: https://riskandinsurance.com/commercial-auto-underwriting-results-show-signs-of-long-awaited-improvement-am-best/ | DatasetOrDate: 2025-2026
- `b56_sticky_shop_floor.png` (clipping) — shows: Sticky Labor and Parts Costs. Side-by-side print clipping on `#EAE4D7` paper over `#F4F1EA` warm background contrasting cooled Used Cars CPI listings in `#1D4ED8` highlight blue against locked-in shop | Source: Federal Reserve Economic Data (FRED) | SourceURL: https://fred.stlouisfed.org/series/CUSR0000SETD | DatasetOrDate: FRED CUSR0000SETA02 & CUSR0000SETD (2019-01-01 to 2026-10-01)
- `b58_two_forces_locked.png` (illustration/hero) — shows: Physical Complexity Meets Legal Inflation. Archival `#1A1918` ink cutaway editorial illustration on `#F4F1EA` warm paper pairing aluminum body panels and bonding seams with a courtroom gavel, accented in `#B87314` | Source: CCC Intelligent Solutions | SourceURL: https://ir.cccis.com/news-releases/news-release-details/ccc-crash-course-2026-report-finds-higher-severity-and-record | DatasetOrDate: 2026
- `b62_litigation_pressure.png` (clipping) — shows: Legal Inflation Keeps Climbing. Excerpted Insurance Information Institute report page mounted on `#EAE4D7` warm paper with `#1A1918` ink margin notes highlighting third-party litigation funding and auto | Source: Insurance Information Institute | SourceURL: https://www.iii.org/blog/rising-litigation-adds-pressure-to-auto-liability-costs | DatasetOrDate: 2016 through 2025
- `b67_household_squeeze.png` (illustration/hero) — shows: A Permanent Household Budget Burden. Warm daylight editorial photograph on `#F4F1EA` tones of a driver holding a paper auto policy renewal beside car keys on a wooden kitchen table, framed with `#CFC8B8` pri | Source: U.S. Bureau of Labor Statistics (BLS) & Federal Reserve Economic Data (FRED) | SourceURL: https://data.bls.gov/timeseries/CUSR0000SETE | DatasetOrDate: BLS CUSR0000SETE (2019-01 to 2026-10); FRED CUSR0000SETD (2019-01-01 to 2026-10-01)

=== NON-NEGOTIABLE DOCUMENTARY WRITING RULES ===
1. OPENING HOOK (Sentence 1, max ~14 words): The first sentence must open a loop the viewer needs closed: a contradiction ("X should be cheaper. It isn't."), a surprising number set against what people expect, or a sharp question the video answers. Make it concrete (a real number from the dossier, a named thing, a real place), never a scene-setting instruction: NO "Open your…", "Imagine…", "Picture this…", "Have you ever…", "Look at…", "In today's world…". Sentence 2 may raise the stakes; the payoff waits until the video explains it. NEVER use abstract AI throat-clearing: "household ledgers", "macroeconomic baselines", "shifted dramatically upward", "sharp shock", "stark trajectory", "cost structure fractured", "unprecedented pace", "welcome back", "let's dive in".
2. STRICT CHAPTER SCOPE & NO REPETITIVE PADDING (NO SPOILERS FOR CHAPTERS 5–5): Stay strictly inside Chapter 4's assigned arc (The Commercial Capital Squeeze). Stay crisp and information-dense inside Chapter 4 (~125s). Do NOT dump stats, carrier combined ratios, or underwriting turnarounds reserved for later chapters inside Chapter 1! In your closing bridge beat, TEASE the upcoming chapters' questions without giving away their numbers or punchlines.
3. STRICT PER-BEAT PROVENANCE & ZERO INVENTED NUMBERS: Every single beat MUST cite its OWN exact `Source:`, `SourceURL:`, and `DatasetOrDate:` from the dossier above. NEVER attribute an industry study or a company's figure to a government statistics agency (or vice versa)! NEVER invent any dollar figure, percentage, carrier loss, or study not in the Grounded Dossier above.
4. PLAIN-ENGLISH JARGON TRANSLATION: Whenever you introduce a technical finance, insurance, or macro term (such as "CAGR", "basis points", or an industry ratio), immediately translate it into plain English in one short phrase on first use (e.g., "a 103 percent ratio—meaning it paid out a dollar and three cents for every dollar it took in").
5. EXPLICIT TIME CUES ON YEAR SHIFTS: Keep chronology crystal clear. Whenever narration shifts backward or forward in time (e.g., jumping from 2024 data back to 2023 figures, or from 2020 to 2026), state the explicit year aloud in that sentence ("Back in 2023...", "By early 2024...") so listeners never lose track of the timeline.
6. ANTI-LLM NATURAL VOICE, BREATHING ROOM & VISUAL GROUNDING:
   - Use natural spoken contractions (`it's`, `here's`, `that's`, `didn't`, `won't`). Avoid stiff uncontracted phrasing (`"it is not"`, `"here is the"`, `"it is easy to"`).
   - STRICTLY BAN AI transitional clichés: `"rewind the tape"`, `"budget emergencies"`, `"hidden forces emerge"`, `"chalk all of this up to"`, `"vanished fast"`, `"follow the money"`.
   - NEVER explain basic math to finance viewers (ban filler like `"meaning higher rates stacked on top of higher rates year after year"`).
   - Narration MUST ONLY reference items, categories, or headlines actually visible in THAT beat's graphic—never mention items absent from the on-screen visual.
   - Aim for at most ONE key statistic per beat, and include narrative/explanatory beats so key facts land cleanly without machine-gunning 15+ figures in 75 seconds.
7. SPOKEN-FIRST ENGLISH FOR TTS:
   - Write natural spoken English. NEVER include `=`, parentheses `()`, base-period strings like `1982-84`, or `"jump of plus X%"`.
   - Spell out single-digit counts before nouns ("four ultrasonic sensors", "two states", "three carriers") so TTS never blurs "4" with "for" or "2" with "to".
   - Mix crisp 4-8 word punchy sentences with 14-22 word analytical sentences for human rhythm.
8. SHOTLIST PACING & REAL PRIMARY-SOURCE ARTIFACTS (`4 to 7 seconds per beat`):
   - Number beat IDs sequentially starting at `b46_<short_slug>` (then `b47_...`). Use `act=act3` for this chapter's beats.
   - NEVER emit two consecutive beats with the same `shot=` type; use 1-3 `media_or_3d_hero` beats per chapter, and no shot type may fill more than 45% of the beats.
   - Alternate cleanly across these 4 shot types (`shot=`):
     - `data_chart` (a time series or comparison bars from the DATA INVENTORY)
     - `stat_callout` (brief kinetic single-figure punch from the DATA INVENTORY)
     - `editorial_clipping` (REAL primary-source artifacts only: actual regulatory filings, company earnings tables, research report pages, official statistics releases, or real documents with actual numbers — NEVER blank `■■■■` forms or fabricated CSS newspaper mockups)
     - `media_or_3d_hero` (a real photo, an editorial illustration, a Blender 3D clip, or a CUSTOM SCENE)
   - CUSTOM SCENES (2-4 per episode, never more than one per chapter, at the moments a mechanism is hardest to picture): a `media_or_3d_hero` beat with `CustomComponent: <PascalCaseName>` and `SceneBrief: <one or two sentences: what moves, in what order, synced to which spoken phrase>`. A custom scene is a bespoke animated diagram (a threshold being crossed, money flowing between parties, parts stacking into a cost), drawn with shapes and short labels — it shows NO number that is not in the DATA INVENTORY. Each scene name is used once.
9. DATA BEATS ARE BUDGETED — EVERY CHART AND STAT CARD NAMES ITS DATA:
   - Every `data_chart` and `stat_callout` beat MUST include a `Data:` line with one ref from the DATA INVENTORY (copy it exactly). Other shot types have no `Data:` line.
   - `data_chart` takes `line:` or `bars:` refs; `stat_callout` takes one `stat:` ref. Combine two time series on one chart with `line:<a> + line:<b>`.
   - Each `stat:` and `bars:` ref may be used by ONE beat in the whole episode. A `line:` series may be used by at most 2 beats, and a reuse MUST change the emphasis: `line:<id>@<label>` draws up to that label and marks it; `line:<id>@<label>..` zooms from that label to the end.
   - NEVER use a ref marked USED UP. When the inventory runs out, carry the argument with `editorial_clipping` and `media_or_3d_hero` beats instead — never invent a number or reuse a chart.
   - A `stat_callout` beat's narration MUST say its figure in digits exactly as the inventory shows it (e.g. "22.6 percent", "$4.9 billion"), and its `Source:` / `SourceURL:` / `DatasetOrDate:` MUST be that inventory item's own source.
   - Every `VisualDirection:` MUST strictly match the Channel Art Direction above.
   - Emit ONLY 1 `[CUE ...]` line per beat referencing an exact verbatim phrase from THAT beat's narration (never repeat cues from other beats).
   - Sound effects are rare: add `sfx=` to a cue ONLY on a chapter's first beat or a `Voice: key` beat (about one per chapter). Every other cue has no `sfx=`.
10. KEY LINES (optional): The opener and the final beat are always voiced with the channel's crisper premium voice. You MAY add a `Voice: key` line to at most 3 other beats in the whole episode — only the biggest reveal or turning-point lines. Most beats have no `Voice:` line.

=== REQUIRED OUTPUT FORMAT (PURE MARKDOWN, NO OUTER CODE FENCES) ===
Output ONLY clean Markdown following this exact structure:

(Output ONLY `## Beat: ...` blocks — do NOT emit a `# Title` line.)

## Beat: b46_hook | shot=media_or_3d_hero | act=act2 | pause=350ms | duration=6s
Chapter: Chapter 4 — <Short Chapter Name>
Headline: <Short Editorial Headline>
Source: <Exact Source Name from Dossier>
SourceURL: <Exact URL from Dossier>
DatasetOrDate: <Exact Dataset or Date>
VisualDirection: <Concrete 1-sentence direction strictly honoring the Channel Art Direction above>

<Spoken narration paragraph for this 4-7 second beat.>

[CUE stage=1 action=reveal sfx=impact]: <exact verbatim phrase from this beat's narration>

## Beat: b47_... | shot=data_chart | act=...
Chapter: ...
Headline: ...
Source: <the inventory item's source>
SourceURL: ...
DatasetOrDate: ...
Data: <one ref from the DATA INVENTORY, e.g. line:<series_id>>
VisualDirection: ...

## Beat: ... | shot=data_chart | act=act2 | pause=450ms | duration=7s
...


---

You are writing Chapter 5 (~30 seconds spoken (6–8 beats, ~69–78 spoken words total), part of a 7-minute documentary) for "Macro Signal" (Follow the hidden money behind the headlines.).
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
    "claim": "Motor vehicle insurance CPI rose 22.6% over 12 months to April 2024, the peak of the surge.",
    "value": "22.6",
    "unit": "percent",
    "source_name": "U.S. Bureau of Labor Statistics (BLS)",
    "source_url": "https://data.bls.gov/timeseries/CUUR0000SETE",
    "dataset_or_date": "CPI-U motor vehicle insurance, 12-month change, April 2024 (not seasonally adjusted)",
    "verified_by_code": true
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

=== DATA INVENTORY (THE ONLY NUMBERS A CHART OR STAT CARD CAN SHOW) ===
TIME SERIES (shot=data_chart):
- `line:s_primary` → Motor Vehicle Insurance CPI: 2019–2026, +52.6% total — U.S. Bureau of Labor Statistics (BLS) & Federal Reserve Economic Data (FRED)  [USED UP — do not use]
- `line:fred_cusr0000setd` → Motor Vehicle Maintenance & Repair CPI: 2019–2026, +54.0% total — Federal Reserve Economic Data (FRED)  [USED UP — do not use]
- `line:fred_cusr0000seta02` → Used Cars & Trucks CPI: 2019–2026, +29.1% total — Federal Reserve Economic Data (FRED)  [USED UP — do not use]
- `line:fred_cpiaucsl` → Overall Consumer Price Index (CPI): 2019–2026, +30.0% total — Federal Reserve Economic Data (FRED)  [USED UP — do not use]
COMPARISON BARS (shot=data_chart):
- `bars:s_comparison` → Cumulative Change (2019–2026): Used Cars & Trucks CPI 29.1%; Overall Consumer Price Index (CPI) 30%; Motor Vehicle Insurance CPI 52.6%; Motor Vehicle Maintenance & Repair CPI 54% — U.S. Bureau of Labor Statistics & FRED (Python computed)  [USED UP — do not use]
SINGLE FIGURES (shot=stat_callout):
- `stat:f_cusr0000sete` → shows **+52.6%** (Motor Vehicle Insurance CPI rose +52.6% from 2019 to 2026 (+6.2% CAGR)) — U.S. Bureau of Labor Statistics (BLS)
- `stat:f_cusr0000setd` → shows **+54.0%** (Motor Vehicle Maintenance & Repair CPI rose +54.0% from 2019 to 2026 (+6.4% CAGR)) — Federal Reserve Economic Data (FRED)  [USED UP — do not use]
- `stat:f_cusr0000seta02` → shows **+29.1%** (Used Cars & Trucks CPI rose +29.1% from 2019 to 2026 (+3.7% CAGR)) — Federal Reserve Economic Data (FRED)  [USED UP — do not use]
- `stat:f_cpiaucsl` → shows **+30.0%** (Overall Consumer Price Index (CPI) rose +30.0% from 2019 to 2026 (+3.8% CAGR)) — Federal Reserve Economic Data (FRED)
- `stat:fact_1` → shows **55%** (Auto insurance rates climbed on average between February 2020 and late 2025/2026.) — Risk & Insurance  [USED UP — do not use]
- `stat:fact_2` → shows **22.6%** (Motor vehicle insurance CPI rose 22.6% over 12 months to April 2024, the peak of the surge.) — U.S. Bureau of Labor Statistics (BLS)  [USED UP — do not use]
- `stat:fact_3` → shows **14.4%** (Personal auto premiums were raised in 2023.) — Risk & Insurance  [USED UP — do not use]
- `stat:fact_4` → shows **12.8%** (Personal auto premiums were raised in 2024.) — Risk & Insurance  [USED UP — do not use]
- `stat:fact_5` → shows **$31,537** (The average loss per commercial auto claim escalated in 2025.) — Risk & Insurance  [USED UP — do not use]
- `stat:mech_1` → shows **$4.9B** ($4.9 billion in underwriting losses in 2024) — Risk & Insurance  [USED UP — do not use]
- `stat:mech_2` → shows **23.1%** (23.1% total loss frequency) — CCC Intelligent Solutions  [USED UP — do not use]
- `stat:mech_3` → shows **$274.8B–$337B** ($274.8 billion to $337 billion in excess losses) — Insurance Information Institute  [USED UP — do not use]

ACTIVE CHAPTER ASSIGNMENT (WRITE ONLY THIS CHAPTER):
- Chapter 5: The Permanent Cost Floor (~30s)
  Key Question: Why will auto insurance premiums stay structurally elevated even after broader consumer inflation cools?
  Assigned Scope / Mechanisms: Single unified synthesis of the three locked-in cost floors—repair complexity, legal costs, and insurer capital—with no chapter-by-chapter recap and no repeated figures

=== PRIOR CHAPTERS ALREADY WRITTEN (DO NOT REPEAT — CONTINUE SEAMLESSLY) ===
Chapter 1 (The Safe-Driver Contradiction) — Covered: The Renewal Bill Shock; Outpacing Everyday Inflation; Pressure One: Modern Repair Complexity; Pressure Two: Courtroom Liability; Pressure Three: Commercial Auto Losses; Vehicle Prices Cooled, Premiums Didn't
Closing beat narration: To see why those bills won't come down, we start inside the modern American body shop.

Chapter 2 (Built to Be Written Off) — Covered: A Minor Dent, A Major Bill; Repair Costs Surged 54.0%; Seven Years Without a Pullback; CCC Tracks the Body-Shop Shift; Record Total Loss Frequency; Nearly One in Four Cars Written Off
Closing beat narration: Yet twisted metal is only half the bill. What happens when a crash leaves the body shop for a courtroom?

Chapter 3 (The Courtroom Multiplier) — Covered: Inside the Auto Liability Courtroom; Triple-I Flags Social Inflation; Billions in Excess Liability Losses; Beyond Normal Economic Inflation; Everyday Inflation Cooled After 2022; Third-Party Litigation Funding Enters
Closing beat narration: When heavy commercial trucking and fleet insurers bleed capital for years, why do everyday drivers pay too?

Chapter 4 (The Commercial Capital Squeeze) — Covered: Commercial Fleets Under Pressure; A Deep Structural Drain; $4.9 Billion in 2024 Losses; Years of Underpriced Fleet Risk; Cumulative Losses Top $10 Billion; Heavier Mass, Larger Claims
Closing beat narration: With repair complexity, courtroom costs, and tightened capital all locked in, will premiums ever come back down?
Do NOT re-introduce the episode or re-state numbers already delivered above. Pick up directly from the prior chapter's closing bridge.

PRODUCER NOTE (MUST HONOR):
# Producer note: rebuild of episode 1

This is a rewrite of an earlier cut. Fixes an external review asked for:
- Open on the contradiction, and reach the first mechanism within 15 seconds: no title card that just repeats 52.6%.
- Say each figure once. Do not re-state $4.9 billion / $10 billion or 52.6% later "for emphasis".
- The final chapter is a 25–30 second conclusion: one synthesis of the three cost floors (repair complexity, legal costs, insurer capital), no recap of each chapter.
- The three pressures are introduced in the same order as the chapters: repairs, then courtrooms, then commercial losses.

## Finished visuals you may reuse
These images already exist. When a beat's line genuinely matches one, add a line `AssetFile: <file name>` to that beat (same shot type as listed, and copy the listed Source / SourceURL / DatasetOrDate exactly). Use each file at most once, and never bend the narration to fit an image. Beats without a matching image are fine: they get new visuals later.
- `b01_renewal_shock.mp4` (illustration/hero) — shows: The Renewal Bill Shock. Warm daylight editorial studio photograph on `#F4F1EA` warm paper desk showing car keys beside a crisp, legible redacted state Department of Insurance / SERFF rate-increa | Source: U.S. Bureau of Labor Statistics (BLS) | SourceURL: https://data.bls.gov/timeseries/CUSR0000SETE | DatasetOrDate: BLS CUSR0000SETE (2019-01 to 2026-10)
- `b04_annual_climb.png` (clipping) — shows: A 6.2% Yearly Pace. Archival print-editorial clipping of the BLS Consumer Price Index series table on `#EAE4D7` newsprint with subtle paper grain, `#1A1918` `IBM Plex Mono` figures showing t | Source: U.S. Bureau of Labor Statistics (BLS) | SourceURL: https://data.bls.gov/timeseries/CUSR0000SETE | DatasetOrDate: BLS CUSR0000SETE (2019-01 to 2026-10)
- `b07_bridge_bodyshop.png` (illustration/hero) — shows: Inside the Modern Body Shop. Archival `#1A1918` ink technical cutaway illustration of a modern sedan front bumper and aluminum body panels on `#F4F1EA` warm paper with `#C62E24` crimson callout lines | Source: CCC Intelligent Solutions | SourceURL: https://ir.cccis.com/news-releases/news-release-details/ccc-crash-course-2026-report-finds-higher-severity-and-record | DatasetOrDate: 2026
- `b08_body_shop_opener.png` (clipping) — shows: A Minor Dent, A Major Bill. Primary-source **CCC Crash Course 2026 Report** data page on `#EAE4D7` paper over `#F4F1EA` warm paper showing the `+54.0%` FRED Motor Vehicle Maintenance & Repair CPI cl | Source: CCC Intelligent Solutions | SourceURL: https://ir.cccis.com/news-releases/news-release-details/ccc-crash-course-2026-report-finds-higher-severity-and-record | DatasetOrDate: 2026
- `b10_one_in_four.png` (clipping) — shows: Nearly One in Four Cars Written Off. Tactile newsprint clipping of the CCC Crash Course 2026 Report laid over #EAE4D7 paper on a #F4F1EA background, with Total Loss Frequency 23.1% underlined in #C62E24 crim | Source: CCC Intelligent Solutions | SourceURL: https://ir.cccis.com/news-releases/news-release-details/ccc-crash-course-2026-report-finds-higher-severity-and-record | DatasetOrDate: 2026
- `b11_old_steel_bumpers.png` (illustration/hero) — shows: When Steel Could Be Hammered Straight. Print-editorial technical drafting illustration in #1A1918 archival ink on warm #F4F1EA paper depicting a classic stamped-steel bumper assembly with simple bolt points ac | Source: CCC Intelligent Solutions | SourceURL: https://ir.cccis.com/news-releases/news-release-details/ccc-crash-course-2026-report-finds-higher-severity-and-record | DatasetOrDate: 2026
- `b19_total_loss_threshold.png` (clipping) — shows: Crossing the Total-Loss Threshold. Tactile clipping from the CCC Crash Course 2026 Report on #EAE4D7 paper showing a dashed #1A1918 Total-Loss Threshold rule crossed by a rising #C62E24 repair cost bar. | Source: CCC Intelligent Solutions | SourceURL: https://ir.cccis.com/news-releases/news-release-details/ccc-crash-course-2026-report-finds-higher-severity-and-record | DatasetOrDate: 2026
- `b21_loss_severity.png` (clipping) — shows: Totaled Cars Drive Up Loss Severity. Primary-source clipping from the CCC Crash Course 2026 Report on #EAE4D7 paper over #F4F1EA background with Higher Severity highlighted in #B87314 ochre ink alongside #1A | Source: CCC Intelligent Solutions | SourceURL: https://ir.cccis.com/news-releases/news-release-details/ccc-crash-course-2026-report-finds-higher-severity-and-record | DatasetOrDate: 2026
- `b23_bridge_courtroom.png` (clipping) — shows: From the Body Shop to the Courtroom. Archival #EAE4D7 clipping of the Insurance Information Institute report headline Rising Litigation Adds Pressure to Auto Liability Costs laid on warm #F4F1EA paper with a | Source: Insurance Information Institute | SourceURL: https://www.iii.org/blog/rising-litigation-adds-pressure-to-auto-liability-costs | DatasetOrDate: 2016 through 2025
- `b24_courtroom_shift.png` (illustration/hero) — shows: Inside the Auto Liability Courtroom. Warm paper `#F4F1EA` editorial ink `#1A1918` illustration of a civil courtroom bench and legal docket on `#EAE4D7` textured stock, accented with `#C62E24` crimson rules, | Source: Insurance Information Institute | SourceURL: https://www.iii.org/blog/rising-litigation-adds-pressure-to-auto-liability-costs | DatasetOrDate: 2016 through 2025
- `b25_social_inflation.png` (clipping) — shows: Triple-I Flags Social Inflation. Tactile print clipping of the Insurance Information Institute report "Rising Litigation Adds Pressure to Auto Liability Costs" on `#EAE4D7` paper over `#F4F1EA` backgroun | Source: Insurance Information Institute | SourceURL: https://www.iii.org/blog/rising-litigation-adds-pressure-to-auto-liability-costs | DatasetOrDate: 2016 through 2025
- `b28_excess_defined.png` (clipping) — shows: Beyond Normal Economic Inflation. Annotated `#EAE4D7` excerpt from Triple-I's auto liability report mounted on `#F4F1EA` paper, featuring a `#1A1918` ink callout defining excess losses above baseline infl | Source: Insurance Information Institute | SourceURL: https://www.iii.org/blog/rising-litigation-adds-pressure-to-auto-liability-costs | DatasetOrDate: 2016 through 2025
- `b29_litigation_funding.png` (illustration/hero) — shows: Third-Party Litigation Funding Enters. Archival ink `#1A1918` cutaway diagram on warm `#F4F1EA` paper illustrating outside investor capital flowing into a legal case folder on `#EAE4D7` stock, accented with `# | Source: Insurance Information Institute | SourceURL: https://www.iii.org/blog/rising-litigation-adds-pressure-to-auto-liability-costs | DatasetOrDate: 2016 through 2025
- `b30_liability_swell.png` (clipping) — shows: Longer Fights, Larger Liability Claims. Primary-source print clipping from the Insurance Information Institute report on `#EAE4D7` stock over `#F4F1EA` paper, underlining auto liability pressure and litigation | Source: Insurance Information Institute | SourceURL: https://www.iii.org/blog/rising-litigation-adds-pressure-to-auto-liability-costs | DatasetOrDate: 2016 through 2025
- `b34_april_2024_peak.png` (clipping) — shows: Annualized Spikes Hit 22.6% in April 2024. Tactile print clipping from Captive.com mounted on `#EAE4D7` archival paper over `#F4F1EA` background, circling the `22.6%` April 2024 annualized rate spike in crimson `# | Source: U.S. Bureau of Labor Statistics (BLS) | SourceURL: https://data.bls.gov/timeseries/CUUR0000SETE | DatasetOrDate: CPI-U motor vehicle insurance, 12-month change, April 2024 (not seasonally adjusted)
- `b37_dual_squeeze.png` (clipping) — shows: Repair Bills Meet Courtroom Severity. Paired `#EAE4D7` editorial report clippings on `#F4F1EA` warm paper contrasting "Physical Repair Complexity" in `#B87314` ochre beside "Auto Liability Litigation" in `#C6 | Source: Insurance Information Institute | SourceURL: https://www.iii.org/blog/rising-litigation-adds-pressure-to-auto-liability-costs | DatasetOrDate: 2016 through 2025
- `b40_commercial_bleed.png` (illustration/hero) — shows: Commercial Fleets Under Pressure. Daylight editorial illustration on `#F4F1EA` warm paper with subtle paper grain showing a line of commercial delivery vans and box trucks drafted in `#1A1918` archival in | Source: Risk & Insurance | SourceURL: https://riskandinsurance.com/commercial-auto-underwriting-results-show-signs-of-long-awaited-improvement-am-best/ | DatasetOrDate: 2024
- `b42_multi_year_deficit.png` (clipping) — shows: Cumulative Losses Top $10 Billion. Primary-source Captive.com industry report clipping resting on `#EAE4D7` tactile paper over `#F4F1EA` background, with the actual "$10 billion" cumulative commercial auto | Source: Captive.com | SourceURL: https://www.captive.com/news/us-commercial-auto-insurers-struggle-as-losses-top-10-billion | DatasetOrDate: 2025
- `b45_commercial_stackup.png` (clipping) — shows: AM Best Commercial Auto Review. Primary-source AM Best Commercial Auto Segment Financial Table on `#EAE4D7` paper over `#F4F1EA` background showing the verified `$31,537` average commercial auto claim ( | Source: Risk & Insurance | SourceURL: https://riskandinsurance.com/commercial-auto-underwriting-results-show-signs-of-long-awaited-improvement-am-best/ | DatasetOrDate: 2025-2026
- `b46_contagion_to_personal.png` (illustration/hero) — shows: Losses Spill Into Personal Policies. Print-editorial archival cutaway illustration on `#F4F1EA` warm paper in `#1A1918` ink showing commercial fleet underwriting folders feeding into personal auto renewal en | Source: Risk & Insurance | SourceURL: https://riskandinsurance.com/commercial-auto-underwriting-results-show-signs-of-long-awaited-improvement-am-best/ | DatasetOrDate: 2025-2026
- `b47_capital_pool.png` (clipping) — shows: Shared P&C Capital Allocation. Primary-source P&C Statutory Financial Statement / Policyholder Surplus Table on `#EAE4D7` paper over `#F4F1EA` background showing the `$4.9B` `2024` commercial auto unde | Source: Risk & Insurance | SourceURL: https://riskandinsurance.com/commercial-auto-underwriting-results-show-signs-of-long-awaited-improvement-am-best/ | DatasetOrDate: 2025-2026
- `b49_long_awaited_turn.png` (clipping) — shows: Early Signs of Stabilization. Primary-source AM Best Multi-Year Commercial Auto Underwriting Table on `#EAE4D7` paper over `#F4F1EA` background contrasting cumulative losses above `$10B` with AM Best' | Source: Risk & Insurance | SourceURL: https://riskandinsurance.com/commercial-auto-underwriting-results-show-signs-of-long-awaited-improvement-am-best/ | DatasetOrDate: 2025-2026
- `b56_sticky_shop_floor.png` (clipping) — shows: Sticky Labor and Parts Costs. Side-by-side print clipping on `#EAE4D7` paper over `#F4F1EA` warm background contrasting cooled Used Cars CPI listings in `#1D4ED8` highlight blue against locked-in shop | Source: Federal Reserve Economic Data (FRED) | SourceURL: https://fred.stlouisfed.org/series/CUSR0000SETD | DatasetOrDate: FRED CUSR0000SETA02 & CUSR0000SETD (2019-01-01 to 2026-10-01)
- `b58_two_forces_locked.png` (illustration/hero) — shows: Physical Complexity Meets Legal Inflation. Archival `#1A1918` ink cutaway editorial illustration on `#F4F1EA` warm paper pairing aluminum body panels and bonding seams with a courtroom gavel, accented in `#B87314` | Source: CCC Intelligent Solutions | SourceURL: https://ir.cccis.com/news-releases/news-release-details/ccc-crash-course-2026-report-finds-higher-severity-and-record | DatasetOrDate: 2026
- `b62_litigation_pressure.png` (clipping) — shows: Legal Inflation Keeps Climbing. Excerpted Insurance Information Institute report page mounted on `#EAE4D7` warm paper with `#1A1918` ink margin notes highlighting third-party litigation funding and auto | Source: Insurance Information Institute | SourceURL: https://www.iii.org/blog/rising-litigation-adds-pressure-to-auto-liability-costs | DatasetOrDate: 2016 through 2025
- `b67_household_squeeze.png` (illustration/hero) — shows: A Permanent Household Budget Burden. Warm daylight editorial photograph on `#F4F1EA` tones of a driver holding a paper auto policy renewal beside car keys on a wooden kitchen table, framed with `#CFC8B8` pri | Source: U.S. Bureau of Labor Statistics (BLS) & Federal Reserve Economic Data (FRED) | SourceURL: https://data.bls.gov/timeseries/CUSR0000SETE | DatasetOrDate: BLS CUSR0000SETE (2019-01 to 2026-10); FRED CUSR0000SETD (2019-01-01 to 2026-10-01)

=== NON-NEGOTIABLE DOCUMENTARY WRITING RULES ===
1. OPENING HOOK (Sentence 1, max ~14 words): The first sentence must open a loop the viewer needs closed: a contradiction ("X should be cheaper. It isn't."), a surprising number set against what people expect, or a sharp question the video answers. Make it concrete (a real number from the dossier, a named thing, a real place), never a scene-setting instruction: NO "Open your…", "Imagine…", "Picture this…", "Have you ever…", "Look at…", "In today's world…". Sentence 2 may raise the stakes; the payoff waits until the video explains it. NEVER use abstract AI throat-clearing: "household ledgers", "macroeconomic baselines", "shifted dramatically upward", "sharp shock", "stark trajectory", "cost structure fractured", "unprecedented pace", "welcome back", "let's dive in".
2. TIGHT PACING & MECHANISM ENTRY (NO REPETITIVE PADDING): Keep Chapter 1 tight (~45s, 4–6 beats max if writing the intro). Deliver the hook + core macro divergence ONCE—NEVER restate the same percentage five ways or explain basic compounding math. Enter Mechanism #1 from the dossier using REAL NAMED ENTITIES before 0:50.
3. STRICT PER-BEAT PROVENANCE & ZERO INVENTED NUMBERS: Every single beat MUST cite its OWN exact `Source:`, `SourceURL:`, and `DatasetOrDate:` from the dossier above. NEVER attribute an industry study or a company's figure to a government statistics agency (or vice versa)! NEVER invent any dollar figure, percentage, carrier loss, or study not in the Grounded Dossier above.
4. PLAIN-ENGLISH JARGON TRANSLATION: Whenever you introduce a technical finance, insurance, or macro term (such as "CAGR", "basis points", or an industry ratio), immediately translate it into plain English in one short phrase on first use (e.g., "a 103 percent ratio—meaning it paid out a dollar and three cents for every dollar it took in").
5. EXPLICIT TIME CUES ON YEAR SHIFTS: Keep chronology crystal clear. Whenever narration shifts backward or forward in time (e.g., jumping from 2024 data back to 2023 figures, or from 2020 to 2026), state the explicit year aloud in that sentence ("Back in 2023...", "By early 2024...") so listeners never lose track of the timeline.
6. ANTI-LLM NATURAL VOICE, BREATHING ROOM & VISUAL GROUNDING:
   - Use natural spoken contractions (`it's`, `here's`, `that's`, `didn't`, `won't`). Avoid stiff uncontracted phrasing (`"it is not"`, `"here is the"`, `"it is easy to"`).
   - STRICTLY BAN AI transitional clichés: `"rewind the tape"`, `"budget emergencies"`, `"hidden forces emerge"`, `"chalk all of this up to"`, `"vanished fast"`, `"follow the money"`.
   - NEVER explain basic math to finance viewers (ban filler like `"meaning higher rates stacked on top of higher rates year after year"`).
   - Narration MUST ONLY reference items, categories, or headlines actually visible in THAT beat's graphic—never mention items absent from the on-screen visual.
   - Aim for at most ONE key statistic per beat, and include narrative/explanatory beats so key facts land cleanly without machine-gunning 15+ figures in 75 seconds.
7. SPOKEN-FIRST ENGLISH FOR TTS:
   - Write natural spoken English. NEVER include `=`, parentheses `()`, base-period strings like `1982-84`, or `"jump of plus X%"`.
   - Spell out single-digit counts before nouns ("four ultrasonic sensors", "two states", "three carriers") so TTS never blurs "4" with "for" or "2" with "to".
   - Mix crisp 4-8 word punchy sentences with 14-22 word analytical sentences for human rhythm.
8. SHOTLIST PACING & REAL PRIMARY-SOURCE ARTIFACTS (`4 to 7 seconds per beat`):
   - Number beat IDs sequentially starting at `b66_<short_slug>` (then `b67_...`). Use `act=payoff` for this final chapter's beats.
   - NEVER emit two consecutive beats with the same `shot=` type; use 1-3 `media_or_3d_hero` beats per chapter, and no shot type may fill more than 45% of the beats.
   - Alternate cleanly across these 4 shot types (`shot=`):
     - `data_chart` (a time series or comparison bars from the DATA INVENTORY)
     - `stat_callout` (brief kinetic single-figure punch from the DATA INVENTORY)
     - `editorial_clipping` (REAL primary-source artifacts only: actual regulatory filings, company earnings tables, research report pages, official statistics releases, or real documents with actual numbers — NEVER blank `■■■■` forms or fabricated CSS newspaper mockups)
     - `media_or_3d_hero` (a real photo, an editorial illustration, a Blender 3D clip, or a CUSTOM SCENE)
   - CUSTOM SCENES (2-4 per episode, never more than one per chapter, at the moments a mechanism is hardest to picture): a `media_or_3d_hero` beat with `CustomComponent: <PascalCaseName>` and `SceneBrief: <one or two sentences: what moves, in what order, synced to which spoken phrase>`. A custom scene is a bespoke animated diagram (a threshold being crossed, money flowing between parties, parts stacking into a cost), drawn with shapes and short labels — it shows NO number that is not in the DATA INVENTORY. Each scene name is used once.
9. DATA BEATS ARE BUDGETED — EVERY CHART AND STAT CARD NAMES ITS DATA:
   - Every `data_chart` and `stat_callout` beat MUST include a `Data:` line with one ref from the DATA INVENTORY (copy it exactly). Other shot types have no `Data:` line.
   - `data_chart` takes `line:` or `bars:` refs; `stat_callout` takes one `stat:` ref. Combine two time series on one chart with `line:<a> + line:<b>`.
   - Each `stat:` and `bars:` ref may be used by ONE beat in the whole episode. A `line:` series may be used by at most 2 beats, and a reuse MUST change the emphasis: `line:<id>@<label>` draws up to that label and marks it; `line:<id>@<label>..` zooms from that label to the end.
   - NEVER use a ref marked USED UP. When the inventory runs out, carry the argument with `editorial_clipping` and `media_or_3d_hero` beats instead — never invent a number or reuse a chart.
   - A `stat_callout` beat's narration MUST say its figure in digits exactly as the inventory shows it (e.g. "22.6 percent", "$4.9 billion"), and its `Source:` / `SourceURL:` / `DatasetOrDate:` MUST be that inventory item's own source.
   - Every `VisualDirection:` MUST strictly match the Channel Art Direction above.
   - Emit ONLY 1 `[CUE ...]` line per beat referencing an exact verbatim phrase from THAT beat's narration (never repeat cues from other beats).
   - Sound effects are rare: add `sfx=` to a cue ONLY on a chapter's first beat or a `Voice: key` beat (about one per chapter). Every other cue has no `sfx=`.
10. KEY LINES (optional): The opener and the final beat are always voiced with the channel's crisper premium voice. You MAY add a `Voice: key` line to at most 3 other beats in the whole episode — only the biggest reveal or turning-point lines. Most beats have no `Voice:` line.

=== REQUIRED OUTPUT FORMAT (PURE MARKDOWN, NO OUTER CODE FENCES) ===
Output ONLY clean Markdown following this exact structure:

(Output ONLY `## Beat: ...` blocks — do NOT emit a `# Title` line.)

## Beat: b66_hook | shot=media_or_3d_hero | act=payoff | pause=350ms | duration=6s
Chapter: Chapter 5 — <Short Chapter Name>
Headline: <Short Editorial Headline>
Source: <Exact Source Name from Dossier>
SourceURL: <Exact URL from Dossier>
DatasetOrDate: <Exact Dataset or Date>
VisualDirection: <Concrete 1-sentence direction strictly honoring the Channel Art Direction above>

<Spoken narration paragraph for this 4-7 second beat.>

[CUE stage=1 action=reveal sfx=impact]: <exact verbatim phrase from this beat's narration>

## Beat: b67_... | shot=data_chart | act=...
Chapter: ...
Headline: ...
Source: <the inventory item's source>
SourceURL: ...
DatasetOrDate: ...
Data: <one ref from the DATA INVENTORY, e.g. line:<series_id>>
VisualDirection: ...

## Beat: ... | shot=data_chart | act=payoff | pause=450ms | duration=7s
...
