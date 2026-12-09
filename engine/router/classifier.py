"""Semantic Channel Character loader and multi-channel trend classifier."""

from __future__ import annotations

from pathlib import Path

import yaml

from engine.llm.base import LLMProvider, cosine_similarity
from engine.models import ChannelProfile, Opportunity, RoutingDecision


def load_channels(channels_dir: Path) -> list[ChannelProfile]:
    """Load all active Channel Character YAML configs (skipping _proposed/ or _* files)."""
    profiles: list[ChannelProfile] = []
    if not channels_dir.exists():
        return profiles
    for path in sorted(channels_dir.glob("*.yaml")):
        if path.name.startswith("_"):
            continue
        raw = yaml.safe_load(path.read_text(encoding="utf-8"))
        if raw:
            profiles.append(ChannelProfile.model_validate(raw))
    return profiles


def _channel_anchor_text(ch: ChannelProfile) -> str:
    return (
        f"{ch.name}. {ch.tagline} {ch.editorial_lens} "
        + " ".join(ch.routing.anchor_topics)
    )


def _opportunity_text(opp: Opportunity) -> str:
    return f"{opp.title}. {opp.angle} {opp.summary} {' '.join(opp.tags)}"


def _keyword_affinity(opp_text: str, anchor_topics: list[str]) -> float:
    opp_words = set(opp_text.lower().replace("-", " ").split())
    anchor_words = set(" ".join(anchor_topics).lower().replace("-", " ").split())
    if not opp_words or not anchor_words:
        return 0.0
    overlap = len(opp_words & anchor_words)
    return min(1.0, overlap / 4.0)


def route_opportunity(
    opp: Opportunity,
    channels: list[ChannelProfile],
    llm: LLMProvider,
    global_rpm_floor: float = 10.0,
) -> RoutingDecision:
    """Route a scored Opportunity to the best matching Channel Character or Incubator."""
    opp_text = _opportunity_text(opp)
    opp_lower = opp_text.lower()

    if opp.estimated_rpm < global_rpm_floor:
        return RoutingDecision(
            opportunity_id=opp.id,
            opportunity_title=opp.title,
            status="rejected",
            reason=f"Estimated RPM (${opp.estimated_rpm:.2f}) below global floor (${global_rpm_floor:.2f}).",
        )

    if not channels:
        return RoutingDecision(
            opportunity_id=opp.id,
            opportunity_title=opp.title,
            status="incubated",
            reason="No active channels configured; routed to Emergent Trend Incubator.",
        )

    texts = [opp_text] + [_channel_anchor_text(ch) for ch in channels]
    vecs = llm.embed(texts)
    opp_vec = vecs[0]

    best_channel: ChannelProfile | None = None
    best_score = -1.0

    for idx, ch in enumerate(channels):
        if any(blk.lower() in opp_lower for blk in ch.routing.blocked_topics):
            continue
        if opp.estimated_rpm < ch.routing.min_rpm:
            continue

        emb_sim = cosine_similarity(opp_vec, vecs[idx + 1])
        kw_aff = _keyword_affinity(opp_text, ch.routing.anchor_topics)
        combined = 0.65 * emb_sim + 0.35 * kw_aff
        if combined > best_score:
            best_score = combined
            best_channel = ch

    if best_channel is not None and best_score >= best_channel.routing.similarity_threshold:
        return RoutingDecision(
            opportunity_id=opp.id,
            opportunity_title=opp.title,
            status="matched_channel",
            channel_slug=best_channel.slug,
            similarity=round(best_score, 3),
            reason=(
                f"Matched '{best_channel.name}' (score={best_score:.3f}, "
                f"RPM=${opp.estimated_rpm:.2f})."
            ),
        )

    return RoutingDecision(
        opportunity_id=opp.id,
        opportunity_title=opp.title,
        status="incubated",
        similarity=round(max(0.0, best_score), 3),
        reason=(
            f"High RPM (${opp.estimated_rpm:.2f}) but outside active channels "
            f"(best score={max(0.0, best_score):.3f}); sent to Emergent Incubator."
        ),
    )
