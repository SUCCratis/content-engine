"""Commercial RPM estimation and composite Opportunity scoring."""

from __future__ import annotations

import re

from engine.models import Opportunity, RawSignal

# Conservative YouTube long-form US/Tier-1 RPM benchmarks ($ per 1,000 views)
_RPM_DOMAIN_BENCHMARKS: list[tuple[tuple[str, ...], float]] = [
    (("mortgage", "housing", "real estate", "credit", "bank", "banks", "debt", "treasury", "loan"), 18.5),
    (("saas", "cloud", "semiconductor", "gpu", "ai", "infrastructure", "cybersecurity", "anthropic", "openai", "nvidia"), 16.5),
    (("earnings", "stock", "inflation", "economy", "tariff", "gdp", "tax", "labor"), 15.0),
    (("nuclear", "grid", "energy", "uranium", "power", "battery", "solar", "transmission"), 14.5),
    (("biotech", "pharma", "clinical", "longevity", "fda", "glp"), 14.0),
    (("software", "coding", "developer", "open source", "robotics", "hardware", "linux", "tcp", "security"), 12.5),
    (("gaming", "steam", "esports", "console"), 7.5),
    (("celebrity", "gossip", "meme", "memes", "drama", "roblox", "prank", "challenge", "film", "movie"), 2.0),
]


def _has_keyword(text: str, kw: str) -> bool:
    return bool(re.search(rf"\b{re.escape(kw)}\b", text))


def estimate_rpm(signal: RawSignal) -> float:
    """Estimate commercial long-form RPM ($) from topic keywords and context."""
    text = f"{signal.title} {signal.summary} {' '.join(signal.tags)}".lower()
    matched_rpms: list[float] = []
    for keywords, rpm in _RPM_DOMAIN_BENCHMARKS:
        if any(_has_keyword(text, kw) for kw in keywords):
            matched_rpms.append(rpm)

    if not matched_rpms:
        return 8.0
    if min(matched_rpms) <= 3.0:
        return min(matched_rpms)
    return round(sum(matched_rpms) / len(matched_rpms), 2)


def _derive_angle(signal: RawSignal, est_rpm: float) -> str:
    """Frame the raw trend into a data-backed editorial angle."""
    title = signal.title.strip().rstrip(".")
    if est_rpm >= 14.0:
        return f"The Hidden Numbers Behind: {title}"
    if est_rpm >= 10.0:
        return f"The Real Economics Of: {title}"
    return f"Breakdown: {title}"


def score_opportunity(signal: RawSignal) -> Opportunity:
    """Compute composite Opportunity Score balancing velocity, outlier ratio, RPM, and saturation."""
    est_rpm = estimate_rpm(signal)
    denom = max(signal.saturation_score, 0.25)
    composite = (
        signal.raw_velocity
        * signal.outlier_ratio
        * est_rpm
        * signal.data_verifiability
    ) / denom

    return Opportunity(
        id=signal.signal_id,
        source=signal.source,
        title=signal.title,
        angle=_derive_angle(signal, est_rpm),
        summary=signal.summary,
        url=signal.url,
        velocity_score=round(signal.raw_velocity, 2),
        outlier_ratio=round(signal.outlier_ratio, 2),
        estimated_rpm=round(est_rpm, 2),
        data_verifiability=round(signal.data_verifiability, 2),
        saturation_score=round(signal.saturation_score, 2),
        composite_score=round(composite, 2),
        tags=signal.tags,
        collected_at=signal.collected_at,
    )


def score_signals(signals: list[RawSignal]) -> list[Opportunity]:
    """Score and rank all signals descending by composite_score."""
    scored = [score_opportunity(s) for s in signals]
    scored.sort(key=lambda o: o.composite_score, reverse=True)
    return scored
