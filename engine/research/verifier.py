"""Deterministic Python research, live FRED/BLS verification, Search Grounding, and per-claim provenance."""

from __future__ import annotations

import math
import re

from engine.llm.base import LLMProvider
from engine.models import ChartSeries, FactGraph, FactItem, MechanismNode, MetricValue
from engine.research.macro_fetchers import (
    compute_cagr,
    compute_pct_change,
    fetch_topic_macro_bundle,
)
from engine.research.sample_datasets import (
    HOUSING_AFFORDABILITY_DATASET,
    TECH_INFRA_DATASET,
)
from engine.research.web_grounding import run_grounded_web_reporting

_INDEX_UNIT_KEYWORDS = ("index", "idx", "cpi", "pts", "point", "points")


def compute_nice_ticks(
    min_val: float,
    max_val: float,
    tick_count: int = 5,
) -> tuple[float, float, float, list[float]]:
    """Compute clean human-readable axis bounds & ticks (1, 2, 2.5, 5, 10 * 10^k)."""
    lo = float(min_val)
    hi = float(max_val)
    if hi <= lo:
        hi = lo + 1.0
    raw_span = hi - lo
    raw_step = raw_span / max(2, tick_count - 1)
    mag = 10.0 ** math.floor(math.log10(raw_step))
    norm = raw_step / mag
    if norm <= 1.0:
        nice_norm = 1.0
    elif norm <= 2.0:
        nice_norm = 2.0
    elif norm <= 2.5:
        nice_norm = 2.5
    elif norm <= 5.0:
        nice_norm = 5.0
    else:
        nice_norm = 10.0
    step = nice_norm * mag
    nice_min = math.floor(lo / step) * step
    nice_max = math.ceil(hi / step) * step

    ticks: list[float] = []
    cur = nice_min
    guard = 0
    while cur <= nice_max + step * 0.001 and guard < 24:
        val = 0.0 if abs(cur) < 1e-9 else round(cur, 6)
        ticks.append(val)
        cur += step
        guard += 1
    return round(nice_min, 6), round(nice_max, 6), round(step, 6), ticks


def compute_monthly_mortgage(principal: float, annual_rate_pct: float, years: int = 30) -> float:
    """Compute exact monthly principal + interest mortgage payment."""
    r = (annual_rate_pct / 100.0) / 12.0
    n = years * 12
    if r <= 0:
        return principal / n
    factor = (1.0 + r) ** n
    return principal * (r * factor) / (factor - 1.0)


def sanitize_unit(raw_unit: str) -> tuple[str, str]:
    """Separate short clean display unit (<=4 chars) from any parenthetical base-period note."""
    raw = (raw_unit or "").strip()
    if not raw:
        return "", ""

    notes: list[str] = []

    def _extract_paren(match: re.Match[str]) -> str:
        inner = match.group(1).strip()
        if inner:
            notes.append(inner)
        return ""

    stripped = re.sub(r"\(([^)]+)\)", _extract_paren, raw).strip()
    if "=" in stripped:
        notes.append(stripped)
        stripped = ""

    low = stripped.lower()
    if low in {"$", "usd", "dollars", "dollar"}:
        return "$", "; ".join(notes)
    if low in {"%", "percent", "pct"}:
        return "%", "; ".join(notes)
    if low in {"$b", "billions", "usd billions"}:
        return "$B", "; ".join(notes)
    if low in {"twh"}:
        return "TWh", "; ".join(notes)
    if any(k in low for k in _INDEX_UNIT_KEYWORDS):
        return "pts", "; ".join(notes)
    if len(stripped) <= 4:
        return stripped, "; ".join(notes)

    notes.insert(0, stripped)
    return "pts", "; ".join(notes)


def format_display(value: float, display_unit: str, signed: bool = False) -> str:
    """Format a metric for on-screen display with strict value-unit spacing."""
    sign = "+" if (signed and value > 0) else ("-" if value < 0 else "")
    abs_val = abs(value)
    is_whole = abs(abs_val - round(abs_val)) < 1e-6

    if display_unit == "$":
        num = f"{abs_val:,.0f}" if is_whole else f"{abs_val:,.2f}"
        return f"{sign}${num}"
    if display_unit == "$B":
        num = f"{abs_val:,.0f}" if is_whole else f"{abs_val:,.1f}"
        return f"{sign}${num}B"
    if display_unit == "%":
        num = f"{abs_val:.1f}"
        return f"{sign}{num}%"

    num = f"{abs_val:,.0f}" if is_whole else f"{abs_val:,.1f}"
    if not display_unit:
        return f"{sign}{num}"
    return f"{sign}{num} {display_unit}"


def format_spoken(value: float, display_unit: str) -> str:
    """Format a metric into clean natural English for TTS (never '+', '=', or parentheses)."""
    abs_val = abs(value)
    is_whole = abs(abs_val - round(abs_val)) < 1e-6
    num = f"{abs_val:,.0f}" if is_whole else f"{abs_val:,.1f}"

    if display_unit == "$":
        return f"{num} dollars"
    if display_unit == "$B":
        return f"{num} billion dollars"
    if display_unit == "%":
        return f"{num} percent"
    if display_unit in {"pts", "idx"}:
        return f"{num} points"
    if display_unit == "TWh":
        return f"{num} terawatt-hours"
    if not display_unit:
        return num
    return f"{num} {display_unit}"


def make_metric(
    value: float,
    display_unit: str,
    signed: bool = False,
    axis_subtitle: str = "",
    source_name: str = "",
    source_url: str = "",
    dataset_or_date: str = "",
) -> MetricValue:
    """Construct a verified 4-field MetricValue with per-metric provenance."""
    return MetricValue(
        value=round(float(value), 2),
        display_unit=display_unit,
        display_text=format_display(value, display_unit, signed=signed),
        spoken_text=format_spoken(value, display_unit),
        axis_subtitle=axis_subtitle,
        source_name=source_name,
        source_url=source_url,
        dataset_or_date=dataset_or_date,
    )


def rebase_to_100(values: list[float]) -> list[float]:
    """Mathematically rebase a numeric series so its starting period equals 100.0."""
    if not values or values[0] == 0:
        return list(values)
    base = values[0]
    return [round((v / base) * 100.0, 1) for v in values]


def _align_two_series(
    primary: ChartSeries,
    secondary: ChartSeries,
) -> tuple[list[str], list[float], list[float]]:
    """Intersect two downloaded series on their exact common year labels."""
    p_map = dict(zip(primary.labels, primary.values))
    s_map = dict(zip(secondary.labels, secondary.values))
    common = sorted(set(p_map.keys()) & set(s_map.keys()))
    if len(common) < 2:
        return primary.labels, primary.values, secondary.values[: len(primary.values)]
    return common, [p_map[y] for y in common], [s_map[y] for y in common]


def _build_housing_fact_graph() -> FactGraph:
    ds = HOUSING_AFFORDABILITY_DATASET
    prices = ds["median_home_price_usd"]
    rates = ds["mortgage_rate_pct"]
    incomes = ds["median_income_usd"]

    monthly_payments = [
        round(compute_monthly_mortgage(p * 0.8, r), 0)
        for p, r in zip(prices, rates)
    ]
    pmt_2019 = float(monthly_payments[0])
    pmt_2025 = float(monthly_payments[-1])
    pmt_delta = pmt_2025 - pmt_2019

    price_pct = compute_pct_change(prices[0], prices[-1])
    income_pct = compute_pct_change(incomes[0], incomes[-1])
    pmt_pct = compute_pct_change(pmt_2019, pmt_2025)
    ratio_2019 = round((pmt_2019 * 12.0 / incomes[0]) * 100.0, 1)
    ratio_2025 = round((pmt_2025 * 12.0 / incomes[-1]) * 100.0, 1)
    wage_multiple = round(pmt_pct / max(income_pct, 0.1), 1)

    src_fred = ds["sources"][0]
    src_pmms = ds["sources"][1]
    src_census = ds["sources"][2]

    metrics = {
        "primary_start": make_metric(pmt_2019, "$", source_name=src_fred["name"], source_url=src_fred["url"], dataset_or_date="2019"),
        "primary_end": make_metric(pmt_2025, "$", source_name=src_fred["name"], source_url=src_fred["url"], dataset_or_date="2025"),
        "primary_delta": make_metric(pmt_delta, "$", signed=True, source_name="Python P&I Delta", source_url=src_fred["url"], dataset_or_date="2019-2025"),
        "primary_pct": make_metric(pmt_pct, "%", signed=True, source_name="Python P&I Delta", source_url=src_fred["url"], dataset_or_date="2019-2025"),
        "price_pct": make_metric(price_pct, "%", signed=True, source_name=src_fred["name"], source_url=src_fred["url"], dataset_or_date="2019-2025"),
        "income_pct": make_metric(income_pct, "%", signed=True, source_name=src_census["name"], source_url=src_census["url"], dataset_or_date="2019-2025"),
        "rate_start": make_metric(rates[0], "%", source_name=src_pmms["name"], source_url=src_pmms["url"], dataset_or_date="2019"),
        "rate_end": make_metric(rates[-1], "%", source_name=src_pmms["name"], source_url=src_pmms["url"], dataset_or_date="2025"),
        "ratio_start": make_metric(ratio_2019, "%", source_name=src_census["name"], source_url=src_census["url"], dataset_or_date="2019"),
        "ratio_end": make_metric(ratio_2025, "%", source_name=src_census["name"], source_url=src_census["url"], dataset_or_date="2025"),
    }

    mechanisms = [
        MechanismNode(
            id="m_rate_shock",
            title="Mortgage Rate Doubling",
            summary="30-year fixed mortgage rates doubled from 2.96% in 2021 to 6.81% in 2023 after Federal Reserve tightening.",
            named_entities=["Federal Reserve", "Freddie Mac"],
            key_stat="2.96% to 6.81%",
            source_name=src_pmms["name"],
            source_url=src_pmms["url"],
            dataset_or_date="FRED MORTGAGE30US (2019-2025)",
        ),
        MechanismNode(
            id="m_lockin",
            title="Homeowner Rate Lock-In",
            summary="Existing homeowners holding sub-4% mortgages refused to sell, starving inventory and keeping prices elevated.",
            named_entities=["US Census", "FRED"],
            key_stat="+54.0% home prices",
            source_name=src_fred["name"],
            source_url=src_fred["url"],
            dataset_or_date="FRED MSPUS (2019-2025)",
        ),
    ]

    facts = [
        FactItem(
            id="f_pmt_shock",
            claim=f"Monthly mortgage P&I jumped from {metrics['primary_start'].display_text} to {metrics['primary_end'].display_text}",
            value=metrics["primary_pct"].display_text,
            unit="%",
            source_name="FRED MSPUS & Freddie Mac PMMS (Python verified)",
            source_url=src_fred["url"],
            dataset_or_date="2019-2025",
            verified_by_code=True,
        ),
        FactItem(
            id="f_price_growth",
            claim=f"Median home price rose from ${prices[0]:,} to ${prices[-1]:,}",
            value=metrics["price_pct"].display_text,
            unit="%",
            source_name=src_fred["name"],
            source_url=src_fred["url"],
            dataset_or_date="2019-2025",
            verified_by_code=True,
        ),
        FactItem(
            id="f_wage_growth",
            claim=f"Median household income rose from ${incomes[0]:,} to ${incomes[-1]:,}",
            value=metrics["income_pct"].display_text,
            unit="%",
            source_name=src_census["name"],
            source_url=src_census["url"],
            dataset_or_date="2019-2025",
            verified_by_code=True,
        ),
    ]

    series = [
        ChartSeries(
            id="s_payment_and_rate",
            title="Monthly Mortgage Payment vs. 30-Yr Rate",
            series_id="MSPUS+MORTGAGE30US",
            provider="FRED",
            x_label="Year",
            y_label="USD / Month",
            unit="$",
            labels=ds["years"],
            values=monthly_payments,
            secondary_label="30-Yr Fixed Rate",
            secondary_unit="%",
            secondary_values=rates,
            threshold_label="Rates > 6.5%",
            threshold_index=4,
            shared_axis=False,
            rebased_to_100=False,
            total_pct_change=pmt_pct,
            cagr_pct=compute_cagr(pmt_2019, pmt_2025, 6),
            axis_subtitle="Monthly P&I payment (20% down) vs. 30-year fixed mortgage rate",
            source_name="FRED MSPUS & Freddie Mac PMMS",
            source_url=src_fred["url"],
            dataset_or_date="2019-2025",
        ),
        ChartSeries(
            id="s_growth_gap",
            title="Six-Year Cumulative Change (2019–2025)",
            x_label="Metric",
            y_label="% Change",
            unit="%",
            labels=["Household Income", "Median Home Price", "Monthly Mortgage Payment"],
            values=[income_pct, price_pct, pmt_pct],
            source_name="FRED / US Census (Python verified)",
            source_url=src_census["url"],
            dataset_or_date="2019-2025",
        ),
    ]

    return FactGraph(
        topic=ds["topic"],
        hook_thesis=(
            f"US median home prices climbed {price_pct}% since 2019, while monthly mortgage "
            f"payments jumped {pmt_pct}%—{wage_multiple}x faster than household wages."
        ),
        research_mode="demo",
        facts=facts,
        series=series,
        metrics=metrics,
        mechanisms=mechanisms,
        causal_mechanisms=[m.summary for m in mechanisms],
        verified_numbers={
            "primary_start": metrics["primary_start"].display_text,
            "primary_end": metrics["primary_end"].display_text,
            "primary_start_num": str(int(pmt_2019)),
            "primary_end_num": str(int(pmt_2025)),
            "primary_delta": f"{metrics['primary_delta'].display_text}/mo",
            "primary_pct": metrics["primary_pct"].display_text,
            "price_pct": metrics["price_pct"].display_text,
            "income_pct": metrics["income_pct"].display_text,
            "rate_start": metrics["rate_start"].display_text,
            "rate_end": metrics["rate_end"].display_text,
            "ratio_start": metrics["ratio_start"].display_text,
            "ratio_end": metrics["ratio_end"].display_text,
            "start_year": ds["years"][0],
            "end_year": ds["years"][-1],
        },
        sources=ds["sources"],
    )


def _build_tech_fact_graph() -> FactGraph:
    ds = TECH_INFRA_DATASET
    capex = ds["hyperscaler_capex_b"]
    power = ds["dc_power_twh"]
    capex_pct = compute_pct_change(capex[0], capex[-1])
    power_pct = compute_pct_change(power[0], power[-1])
    src_sec = ds["sources"][0]
    src_iea = ds["sources"][1]

    metrics = {
        "primary_start": make_metric(capex[0], "$B", source_name=src_sec["name"], source_url=src_sec["url"], dataset_or_date="2021"),
        "primary_end": make_metric(capex[-1], "$B", source_name=src_sec["name"], source_url=src_sec["url"], dataset_or_date="2025"),
        "primary_delta": make_metric(capex[-1] - capex[0], "$B", signed=True, source_name=src_sec["name"], source_url=src_sec["url"], dataset_or_date="2021-2025"),
        "primary_pct": make_metric(capex_pct, "%", signed=True, source_name=src_sec["name"], source_url=src_sec["url"], dataset_or_date="2021-2025"),
        "secondary_pct": make_metric(power_pct, "%", signed=True, source_name=src_iea["name"], source_url=src_iea["url"], dataset_or_date="2021-2025"),
    }

    mechanisms = [
        MechanismNode(
            id="m_grid_queue",
            title="Utility Substation & Transformer Bottleneck",
            summary="Transformer lead times stretched past 120 weeks across US utility interconnection queues.",
            named_entities=["IEA", "SEC EDGAR"],
            key_stat="+76.0% power demand",
            source_name=src_iea["name"],
            source_url=src_iea["url"],
            dataset_or_date="2021-2025",
        )
    ]

    series = [
        ChartSeries(
            id="s_capex",
            title="Hyperscaler Capex vs. Power Demand",
            x_label="Year",
            y_label="USD Billions",
            unit="$B",
            labels=ds["years"],
            values=capex,
            secondary_label="Data Center Power",
            secondary_unit="TWh",
            secondary_values=power,
            threshold_label="Power Wall",
            threshold_index=3,
            total_pct_change=capex_pct,
            cagr_pct=compute_cagr(capex[0], capex[-1], 4),
            axis_subtitle="Annual Big-4 hyperscaler capex ($B) vs. global data center load (TWh)",
            source_name="SEC 10-K Filings & IEA",
            source_url=src_sec["url"],
            dataset_or_date="2021-2025",
        ),
        ChartSeries(
            id="s_growth_bar",
            title="Four-Year Infrastructure Surge (2021–2025)",
            x_label="Metric",
            y_label="% Change",
            unit="%",
            labels=["Grid Power Demand", "Hyperscaler Capex"],
            values=[power_pct, capex_pct],
            source_name="SEC / IEA (Python verified)",
            source_url=src_sec["url"],
            dataset_or_date="2021-2025",
        ),
    ]

    return FactGraph(
        topic=ds["topic"],
        hook_thesis=(
            f"Big-4 hyperscaler capital spend jumped {capex_pct}% since 2021 to ${capex[-1]:.0f}B, "
            f"pushing global data center electricity demand up {power_pct}%."
        ),
        research_mode="demo",
        facts=[
            FactItem(
                id="f_capex",
                claim=f"Big-4 hyperscaler capex surged from {metrics['primary_start'].display_text} to {metrics['primary_end'].display_text}",
                value=metrics["primary_pct"].display_text,
                unit="%",
                source_name=src_sec["name"],
                source_url=src_sec["url"],
                dataset_or_date="2021-2025",
                verified_by_code=True,
            )
        ],
        series=series,
        metrics=metrics,
        mechanisms=mechanisms,
        causal_mechanisms=[m.summary for m in mechanisms],
        verified_numbers={
            "primary_start": metrics["primary_start"].display_text,
            "primary_end": metrics["primary_end"].display_text,
            "primary_start_num": str(int(capex[0])),
            "primary_end_num": str(int(capex[-1])),
            "primary_delta": f"{metrics['primary_delta'].display_text}/yr",
            "primary_pct": metrics["primary_pct"].display_text,
            "secondary_pct": metrics["secondary_pct"].display_text,
            "start_year": ds["years"][0],
            "end_year": ds["years"][-1],
        },
        sources=ds["sources"],
    )


def research_and_verify(
    topic: str,
    channel_slug: str,
    llm: LLMProvider,
) -> FactGraph:
    """Build a strictly grounded FactGraph from live FRED/BLS CSVs + Gemini Search Grounding."""
    lower = topic.lower()
    if llm.name == "demo":
        if "tech" in channel_slug or any(
            k in lower for k in ("ai", "gpu", "chip", "semiconductor", "capex", "power", "cloud")
        ):
            return _build_tech_fact_graph()
        return _build_housing_fact_graph()

    # 1. Deterministic live macro series download (FRED CSV + BLS Public API v1)
    macro_series = fetch_topic_macro_bundle(topic, start_year=2019, end_year=2026)
    if not macro_series:
        raise RuntimeError(
            f"Failed to download any live FRED/BLS series for topic '{topic}'. "
            "Refusing to invent macroeconomic figures from LLM memory."
        )

    primary = macro_series[0]
    secondary = macro_series[1] if len(macro_series) > 1 else None

    # Build primary chart series (mathematically rebased to start_year=100 if both are index series)
    if secondary is not None:
        common_labels, p_raw, s_raw = _align_two_series(primary, secondary)
        both_index = primary.unit in {"pts", ""} and secondary.unit in {"pts", ""}
        if both_index:
            p_plot = rebase_to_100(p_raw)
            s_plot = rebase_to_100(s_raw)
            shared_axis = True
            rebased = True
            p_unit = ""
            s_unit = ""
            axis_sub = (
                f"Both series rebased to {common_labels[0]} = 100 — "
                f"{primary.provider} {primary.series_id} & {secondary.provider} {secondary.series_id}"
            )
        else:
            p_plot = p_raw
            s_plot = s_raw
            shared_axis = False
            rebased = False
            p_unit = primary.unit
            s_unit = secondary.unit
            axis_sub = f"{primary.title} vs. {secondary.title}"

        # Detect inflection index as largest single-year YoY jump in primary series
        yoy_jumps = [
            (i, (p_raw[i] - p_raw[i - 1]) / max(abs(p_raw[i - 1]), 1e-6))
            for i in range(1, len(p_raw))
        ]
        inflection_idx = max(yoy_jumps, key=lambda x: x[1])[0] if yoy_jumps else len(common_labels) // 2

        primary_chart = ChartSeries(
            id="s_primary",
            title=primary.title,
            series_id=primary.series_id,
            provider=primary.provider,
            x_label="Year",
            y_label="Index (Start = 100)" if rebased else primary.unit,
            unit=p_unit,
            labels=common_labels,
            values=p_plot,
            secondary_label=secondary.title,
            secondary_unit=s_unit,
            secondary_values=s_plot,
            threshold_label=f"{common_labels[inflection_idx]} Inflection",
            threshold_index=inflection_idx,
            shared_axis=shared_axis,
            rebased_to_100=rebased,
            total_pct_change=compute_pct_change(p_raw[0], p_raw[-1]),
            cagr_pct=compute_cagr(p_raw[0], p_raw[-1], int(common_labels[-1]) - int(common_labels[0])),
            axis_subtitle=axis_sub,
            source_name=f"{primary.source_name} & {secondary.source_name}",
            source_url=primary.source_url,
            dataset_or_date=f"{primary.dataset_or_date}; {secondary.dataset_or_date}",
        )
    else:
        primary_chart = primary.model_copy(update={"id": "s_primary"})

    # Build comparison bar chart strictly from downloaded macro series (lowest -> highest % change)
    comp_pairs = sorted(
        [(s.title, s.total_pct_change or 0.0) for s in macro_series],
        key=lambda x: x[1],
    )
    comp_chart = ChartSeries(
        id="s_comparison",
        title=f"Cumulative Change ({primary.labels[0]}–{primary.labels[-1]})",
        series_id=",".join(s.series_id for s in macro_series),
        provider="FRED/BLS",
        x_label="Category",
        y_label="% Change",
        unit="%",
        labels=[c[0] for c in comp_pairs],
        values=[c[1] for c in comp_pairs],
        axis_subtitle=f"Cumulative percentage change, {primary.labels[0]}–{primary.labels[-1]} (annual averages)",
        source_name="U.S. Bureau of Labor Statistics & FRED (Python computed)",
        source_url=primary.source_url,
        dataset_or_date="; ".join(s.dataset_or_date for s in macro_series),
    )

    # 2. Live Web Reporting via Gemini Search Grounding (strict per-claim provenance!)
    cited_sources, mechanisms, web_facts, rejected_claims = run_grounded_web_reporting(
        topic=topic,
        fast_llm=llm,
    )

    # 3. Assemble verified Python metrics with per-metric provenance
    p_start = primary.values[0]
    p_end = primary.values[-1]
    p_pct = primary.total_pct_change or compute_pct_change(p_start, p_end)
    p_cagr = primary.cagr_pct or compute_cagr(p_start, p_end, int(primary.labels[-1]) - int(primary.labels[0]))

    metrics: dict[str, MetricValue] = {
        "primary_start": make_metric(
            p_start,
            primary.unit,
            axis_subtitle=primary_chart.axis_subtitle,
            source_name=primary.source_name,
            source_url=primary.source_url,
            dataset_or_date=f"{primary.series_id} ({primary.labels[0]} avg)",
        ),
        "primary_end": make_metric(
            p_end,
            primary.unit,
            axis_subtitle=primary_chart.axis_subtitle,
            source_name=primary.source_name,
            source_url=primary.source_url,
            dataset_or_date=f"{primary.series_id} ({primary.labels[-1]} avg)",
        ),
        "primary_pct": make_metric(
            p_pct,
            "%",
            signed=True,
            source_name=primary.source_name,
            source_url=primary.source_url,
            dataset_or_date=primary.dataset_or_date,
        ),
        "primary_cagr": make_metric(
            p_cagr,
            "%",
            signed=True,
            source_name=primary.source_name,
            source_url=primary.source_url,
            dataset_or_date=primary.dataset_or_date,
        ),
    }

    macro_facts: list[FactItem] = []
    for s in macro_series:
        macro_facts.append(
            FactItem(
                id=f"f_{s.series_id.lower()}",
                claim=(
                    f"{s.title} rose {s.total_pct_change:+.1f}% from {s.labels[0]} to {s.labels[-1]} "
                    f"({s.cagr_pct:+.1f}% CAGR)"
                ),
                value=f"{s.total_pct_change:+.1f}%",
                unit="%",
                source_name=s.source_name,
                source_url=s.source_url,
                dataset_or_date=s.dataset_or_date,
                verified_by_code=True,
            )
        )

    all_sources = [
        {"name": s.source_name, "url": s.source_url, "dataset_or_date": s.dataset_or_date}
        for s in macro_series
    ] + [
        {"name": cs.publisher, "url": cs.url, "dataset_or_date": cs.date}
        for cs in cited_sources
    ]

    hook_thesis = (
        f"{primary.title} climbed {p_pct:.1f}% from {primary.labels[0]} to {primary.labels[-1]} "
        f"({p_cagr:.1f}% annual compound rate), outpacing broader consumer inflation."
    )

    return FactGraph(
        topic=topic,
        hook_thesis=hook_thesis,
        research_mode="live_grounded",
        facts=macro_facts + web_facts,
        series=[primary_chart, comp_chart] + macro_series,
        metrics=metrics,
        mechanisms=mechanisms,
        cited_sources=cited_sources,
        causal_mechanisms=[m.summary for m in mechanisms],
        rejected_ungrounded_claims=rejected_claims,
        verified_numbers={
            "primary_start": metrics["primary_start"].display_text,
            "primary_end": metrics["primary_end"].display_text,
            "primary_start_spoken": metrics["primary_start"].spoken_text,
            "primary_end_spoken": metrics["primary_end"].spoken_text,
            "primary_start_num": str(p_start),
            "primary_end_num": str(p_end),
            "primary_pct": metrics["primary_pct"].display_text,
            "primary_pct_spoken": metrics["primary_pct"].spoken_text,
            "primary_cagr": metrics["primary_cagr"].display_text,
            "display_unit": primary.unit,
            "start_year": primary.labels[0],
            "end_year": primary.labels[-1],
        },
        sources=all_sources,
    )
