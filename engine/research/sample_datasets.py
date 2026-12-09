"""Structured verifiable datasets for deterministic Python math & v2 demo proofs."""

from __future__ import annotations

HOUSING_AFFORDABILITY_DATASET = {
    "topic": "Why US Housing Became Unaffordable: The Real 2019-2025 Numbers",
    "years": ["2019", "2020", "2021", "2022", "2023", "2024", "2025"],
    # Median home price proxy ($ USD) based on FRED MSPUS / NAR public series
    "median_home_price_usd": [321500, 336900, 397100, 442600, 428700, 434000, 495000],
    # 30-year fixed mortgage average annual rate (%) based on Freddie Mac PMMS / FRED MORTGAGE30US
    "mortgage_rate_pct": [3.94, 3.11, 2.96, 5.34, 6.81, 6.72, 6.65],
    # Median household nominal income ($ USD) proxy based on US Census / FRED MEHOINUSA646N
    "median_income_usd": [68703, 67521, 70784, 74580, 80610, 82400, 84900],
    "sources": [
        {"name": "FRED / US Census (MSPUS)", "url": "https://fred.stlouisfed.org/series/MSPUS"},
        {"name": "Freddie Mac PMMS (MORTGAGE30US)", "url": "https://fred.stlouisfed.org/series/MORTGAGE30US"},
        {"name": "US Census Median Income", "url": "https://fred.stlouisfed.org/series/MEHOINUSA646N"},
    ],
}

TECH_INFRA_DATASET = {
    "topic": "The $315B AI Data Center Bottleneck: Power vs Compute Economics",
    "years": ["2021", "2022", "2023", "2024", "2025"],
    # Combined Big-4 hyperscaler capex ($B)
    "hyperscaler_capex_b": [128.0, 152.0, 148.0, 224.0, 315.0],
    # Estimated global data-center electricity demand (TWh)
    "dc_power_twh": [290.0, 325.0, 360.0, 415.0, 510.0],
    "sources": [
        {"name": "Hyperscaler 10-K Filings (SEC EDGAR)", "url": "https://www.sec.gov/edgar"},
        {"name": "IEA Electricity & Data Centres Report", "url": "https://www.iea.org"},
    ],
}
