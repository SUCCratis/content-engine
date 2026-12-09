"""Deterministic live macro data fetchers: FRED CSV, BLS Public API v1, and World Bank."""

from __future__ import annotations

import csv
import io
from collections import defaultdict
from dataclasses import dataclass

import requests

from engine.models import ChartSeries


@dataclass
class ParsedSeriesResult:
    """Deterministic Python aggregation of a downloaded public macro time series."""

    series_id: str
    provider: str
    labels: list[str]
    values: list[float]
    first_date: str
    last_date: str
    total_pct_change: float
    cagr_pct: float
    source_name: str
    source_url: str
    dataset_or_date: str


def compute_cagr(start: float, end: float, periods: int) -> float:
    """Compute Compound Annual Growth Rate (%) rounded to 2 decimals."""
    if start <= 0 or end <= 0 or periods <= 0:
        return 0.0
    return round((((end / start) ** (1.0 / periods)) - 1.0) * 100.0, 2)


def compute_pct_change(start: float, end: float) -> float:
    """Compute percentage change rounded to 1 decimal place."""
    if start == 0:
        return 0.0
    return round(((end - start) / start) * 100.0, 1)


def parse_fred_csv(
    csv_text: str,
    series_id: str,
    start_year: int = 2019,
    end_year: int = 2026,
) -> ParsedSeriesResult:
    """Parse raw FRED fredgraph.csv text into annual averages, total % change, and CAGR."""
    reader = csv.DictReader(io.StringIO(csv_text))
    if not reader.fieldnames:
        raise ValueError(f"Empty or malformed FRED CSV for series {series_id}")

    date_col = "observation_date" if "observation_date" in reader.fieldnames else reader.fieldnames[0]
    val_col = series_id if series_id in reader.fieldnames else reader.fieldnames[1]

    by_year: dict[int, list[float]] = defaultdict(list)
    valid_dates: list[str] = []

    for row in reader:
        d_str = (row.get(date_col) or "").strip()
        v_str = (row.get(val_col) or "").strip()
        if not d_str or not v_str or v_str == ".":
            continue
        try:
            year = int(d_str[:4])
            val = float(v_str)
        except ValueError:
            continue
        if start_year <= year <= end_year:
            by_year[year].append(val)
            valid_dates.append(d_str)

    if len(by_year) < 2:
        raise ValueError(f"Insufficient FRED observations for {series_id} in {start_year}-{end_year}")

    years_sorted = sorted(by_year.keys())
    labels = [str(y) for y in years_sorted]
    values = [round(sum(by_year[y]) / len(by_year[y]), 2) for y in years_sorted]
    first_date = min(valid_dates)
    last_date = max(valid_dates)
    pct = compute_pct_change(values[0], values[-1])
    cagr = compute_cagr(values[0], values[-1], years_sorted[-1] - years_sorted[0])

    return ParsedSeriesResult(
        series_id=series_id,
        provider="FRED",
        labels=labels,
        values=values,
        first_date=first_date,
        last_date=last_date,
        total_pct_change=pct,
        cagr_pct=cagr,
        source_name="Federal Reserve Economic Data (FRED)",
        source_url=f"https://fred.stlouisfed.org/series/{series_id}",
        dataset_or_date=f"FRED {series_id} ({first_date} to {last_date})",
    )


def fetch_fred_series(
    series_id: str,
    title: str,
    unit: str = "pts",
    start_year: int = 2019,
    end_year: int = 2026,
    timeout: float = 15.0,
) -> ChartSeries:
    """Download a live public FRED CSV time series (no API key required)."""
    url = f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={series_id}"
    resp = requests.get(url, timeout=timeout)
    resp.raise_for_status()
    if "<html" in resp.text[:200].lower():
        raise ValueError(f"FRED returned HTML error page instead of CSV for {series_id}")

    parsed = parse_fred_csv(resp.text, series_id, start_year=start_year, end_year=end_year)
    return ChartSeries(
        id=f"fred_{series_id.lower()}",
        title=title,
        series_id=series_id,
        provider="FRED",
        x_label="Year",
        y_label=unit or "Index",
        unit=unit,
        labels=parsed.labels,
        values=parsed.values,
        total_pct_change=parsed.total_pct_change,
        cagr_pct=parsed.cagr_pct,
        source_name=parsed.source_name,
        source_url=parsed.source_url,
        dataset_or_date=parsed.dataset_or_date,
    )


def fetch_bls_series(
    series_id: str,
    title: str,
    unit: str = "pts",
    start_year: int = 2019,
    end_year: int = 2026,
    timeout: float = 15.0,
) -> ChartSeries:
    """Download a live public BLS Public API v1 time series (no API key required, up to 10 years)."""
    url = "https://api.bls.gov/publicAPI/v1/timeseries/data/"
    resp = requests.post(
        url,
        json={"seriesid": [series_id], "startyear": str(start_year), "endyear": str(end_year)},
        timeout=timeout,
    )
    resp.raise_for_status()
    payload = resp.json()
    series_list = payload.get("Results", {}).get("series", [])
    if not series_list or not series_list[0].get("data"):
        raise ValueError(f"No BLS data returned for series {series_id}")

    by_year: dict[int, list[float]] = defaultdict(list)
    ym_points: list[str] = []
    for row in series_list[0]["data"]:
        period = str(row.get("period", ""))
        if not period.startswith("M") or period == "M13":
            continue
        try:
            year = int(row["year"])
            val = float(row["value"])
        except (KeyError, ValueError):
            continue
        if start_year <= year <= end_year:
            by_year[year].append(val)
            ym_points.append(f"{year}-{period[1:]}")

    if len(by_year) < 2:
        raise ValueError(f"Insufficient BLS observations for {series_id} in {start_year}-{end_year}")

    years_sorted = sorted(by_year.keys())
    labels = [str(y) for y in years_sorted]
    values = [round(sum(by_year[y]) / len(by_year[y]), 2) for y in years_sorted]
    first_ym = min(ym_points)
    last_ym = max(ym_points)
    pct = compute_pct_change(values[0], values[-1])
    cagr = compute_cagr(values[0], values[-1], years_sorted[-1] - years_sorted[0])

    return ChartSeries(
        id=f"bls_{series_id.lower()}",
        title=title,
        series_id=series_id,
        provider="BLS",
        x_label="Year",
        y_label=unit or "Index",
        unit=unit,
        labels=labels,
        values=values,
        total_pct_change=pct,
        cagr_pct=cagr,
        source_name="U.S. Bureau of Labor Statistics (BLS)",
        source_url=f"https://data.bls.gov/timeseries/{series_id}",
        dataset_or_date=f"BLS {series_id} ({first_ym} to {last_ym})",
    )


def fetch_worldbank_indicator(
    indicator: str,
    title: str,
    country: str = "USA",
    unit: str = "",
    start_year: int = 2018,
    end_year: int = 2026,
    timeout: float = 15.0,
) -> ChartSeries:
    """Download an annual indicator from the public World Bank v2 API."""
    url = (
        f"https://api.worldbank.org/v2/country/{country}/indicator/{indicator}"
        f"?format=json&date={start_year}:{end_year}&per_page=100"
    )
    resp = requests.get(url, timeout=timeout)
    resp.raise_for_status()
    data = resp.json()
    rows = data[1] if isinstance(data, list) and len(data) > 1 and data[1] else []
    pts: list[tuple[int, float]] = []
    for row in rows:
        if row.get("value") is not None:
            pts.append((int(row["date"]), round(float(row["value"]), 2)))
    pts.sort(key=lambda x: x[0])
    if len(pts) < 2:
        raise ValueError(f"Insufficient World Bank points for {indicator}")

    labels = [str(y) for y, _ in pts]
    values = [v for _, v in pts]
    pct = compute_pct_change(values[0], values[-1])
    cagr = compute_cagr(values[0], values[-1], pts[-1][0] - pts[0][0])

    return ChartSeries(
        id=f"wb_{indicator.lower().replace('.', '_')}",
        title=title,
        series_id=indicator,
        provider="WorldBank",
        x_label="Year",
        y_label=unit or "Value",
        unit=unit,
        labels=labels,
        values=values,
        total_pct_change=pct,
        cagr_pct=cagr,
        source_name="World Bank Open Data",
        source_url=f"https://data.worldbank.org/indicator/{indicator}?locations={country}",
        dataset_or_date=f"World Bank {indicator} ({labels[0]} to {labels[-1]})",
    )


def fetch_topic_macro_bundle(topic: str, start_year: int = 2019, end_year: int = 2026) -> list[ChartSeries]:
    """Fetch verified real-world FRED + BLS series matching a topic domain."""
    low = topic.lower()
    specs: list[tuple[str, str, str, str]] = []

    if any(k in low for k in ("auto insurance", "car insurance", "motor vehicle insurance")):
        specs = [
            ("BLS", "CUSR0000SETE", "Motor Vehicle Insurance CPI", "pts"),
            ("FRED", "CUSR0000SETD", "Motor Vehicle Maintenance & Repair CPI", "pts"),
            ("FRED", "CUSR0000SETA02", "Used Cars & Trucks CPI", "pts"),
            ("FRED", "CPIAUCSL", "Overall Consumer Price Index (CPI)", "pts"),
        ]
    elif any(k in low for k in ("housing", "mortgage", "home price", "rent")):
        specs = [
            ("FRED", "MSPUS", "Median Sales Price of US Houses Sold", "$"),
            ("FRED", "MORTGAGE30US", "30-Year Fixed Mortgage Rate", "%"),
            ("FRED", "CPIAUCSL", "Overall Consumer Price Index (CPI)", "pts"),
        ]
    else:
        specs = [
            ("FRED", "CPIAUCSL", "Overall Consumer Price Index (CPI)", "pts"),
        ]

    fetched: list[ChartSeries] = []
    for provider, sid, title, unit in specs:
        try:
            if provider == "BLS":
                fetched.append(fetch_bls_series(sid, title, unit, start_year, end_year))
            else:
                fetched.append(fetch_fred_series(sid, title, unit, start_year, end_year))
        except Exception:
            continue
    return fetched
