"""Live public signal collectors (Wikimedia Pageviews, Hacker News, optional YouTube Outliers)."""

from __future__ import annotations

import hashlib
import re
from datetime import datetime, timedelta, timezone

import httpx

from engine.models import RawSignal

_WIKI_SKIP_PREFIXES = (
    "Main_Page",
    "Special:",
    "Wikipedia:",
    "File:",
    "Portal:",
    "Help:",
    "Category:",
    "Talk:",
)

_HIGH_SIGNAL_KEYWORDS = {
    "ai",
    "nvidia",
    "openai",
    "anthropic",
    "housing",
    "mortgage",
    "inflation",
    "federal",
    "tariff",
    "semiconductor",
    "chip",
    "tsmc",
    "nuclear",
    "grid",
    "energy",
    "power",
    "data center",
    "debt",
    "bank",
    "cloud",
    "stock",
    "earnings",
    "gdp",
    "economy",
    "rent",
    "ev",
    "battery",
    "quantum",
    "cyber",
    "saas",
    "layoff",
    "rate",
}


def _make_id(source: str, title: str) -> str:
    return hashlib.sha1(f"{source}:{title.lower()}".encode("utf-8")).hexdigest()[:12]


def _extract_tags(text: str) -> list[str]:
    tokens = re.findall(r"[a-zA-Z0-9]{3,}", text.lower())
    seen: list[str] = []
    for tok in tokens:
        if tok not in seen:
            seen.append(tok)
        if len(seen) >= 8:
            break
    return seen


def fetch_wikimedia_spikes(limit: int = 12) -> list[RawSignal]:
    """Fetch top viewed Wikipedia articles from 2 days ago to spot public curiosity spikes."""
    target_day = datetime.now(timezone.utc) - timedelta(days=2)
    url = (
        "https://wikimedia.org/api/rest_v1/metrics/pageviews/top/"
        f"en.wikipedia/all-access/{target_day:%Y/%m/%d}"
    )
    headers = {"User-Agent": "ContentEngine/0.1 (research radar)"}
    signals: list[RawSignal] = []

    with httpx.Client(timeout=12.0, headers=headers) as client:
        resp = client.get(url)
        resp.raise_for_status()
        data = resp.json()

    articles = data.get("items", [{}])[0].get("articles", [])
    for item in articles:
        article = item.get("article", "")
        views = int(item.get("views", 0))
        if any(article.startswith(p) for p in _WIKI_SKIP_PREFIXES):
            continue
        if views < 45_000:
            continue
        clean_title = article.replace("_", " ")
        # Prioritize commercial/systemic curiosity over pure pop-culture noise
        lower = clean_title.lower()
        keyword_boost = (
            1.5
            if any(re.search(rf"\b{re.escape(k)}\b", lower) for k in _HIGH_SIGNAL_KEYWORDS)
            else 0.75
        )
        velocity = min(10.0, (views / 120_000.0) * keyword_boost)
        signals.append(
            RawSignal(
                signal_id=_make_id("wikimedia", clean_title),
                source="wikimedia_pageviews",
                title=clean_title,
                summary=f"Wikipedia curiosity spike: {views:,} daily views on {target_day:%Y-%m-%d}.",
                url=f"https://en.wikipedia.org/wiki/{article}",
                raw_velocity=round(max(1.2, velocity), 2),
                outlier_ratio=round(1.6 * keyword_boost, 2),
                data_verifiability=0.85,
                saturation_score=0.45,
                tags=_extract_tags(clean_title),
            )
        )
        if len(signals) >= limit:
            break
    return signals


def fetch_hackernews_rising(limit: int = 15) -> list[RawSignal]:
    """Fetch top Hacker News stories as an early indicator of tech & business traction."""
    base = "https://hacker-news.firebaseio.com/v0"
    signals: list[RawSignal] = []

    with httpx.Client(timeout=12.0) as client:
        ids_resp = client.get(f"{base}/topstories.json")
        ids_resp.raise_for_status()
        top_ids = ids_resp.json()[:35]

        for story_id in top_ids:
            item_resp = client.get(f"{base}/item/{story_id}.json")
            if item_resp.status_code != 200:
                continue
            item = item_resp.json() or {}
            title = (item.get("title") or "").strip()
            score = int(item.get("score") or 0)
            comments = int(item.get("descendants") or 0)
            if not title or score < 60:
                continue

            velocity = min(10.0, (score / 120.0) + (comments / 150.0))
            outlier = min(6.0, 1.5 + (comments / max(score, 1)) * 2.5)
            signals.append(
                RawSignal(
                    signal_id=_make_id("hackernews", str(story_id)),
                    source="hacker_news",
                    title=title,
                    summary=f"HN traction: {score} points and {comments} comments.",
                    url=item.get("url") or f"https://news.ycombinator.com/item?id={story_id}",
                    raw_velocity=round(max(1.5, velocity), 2),
                    outlier_ratio=round(outlier, 2),
                    data_verifiability=0.8,
                    saturation_score=0.4,
                    tags=_extract_tags(title),
                )
            )
            if len(signals) >= limit:
                break
    return signals


def fetch_youtube_outliers(api_key: str, query: str = "housing economics OR AI infrastructure", limit: int = 8) -> list[RawSignal]:
    """Scan YouTube Data API v3 for videos outperforming their channel subscriber base."""
    if not api_key:
        return []
    signals: list[RawSignal] = []
    base = "https://www.googleapis.com/youtube/v3"
    published_after = (datetime.now(timezone.utc) - timedelta(days=14)).strftime("%Y-%m-%dT%H:%M:%SZ")

    with httpx.Client(timeout=15.0) as client:
        search = client.get(
            f"{base}/search",
            params={
                "part": "snippet",
                "q": query,
                "type": "video",
                "order": "viewCount",
                "publishedAfter": published_after,
                "maxResults": limit,
                "key": api_key,
            },
        )
        search.raise_for_status()
        items = search.json().get("items", [])
        video_ids = [it["id"]["videoId"] for it in items if it.get("id", {}).get("videoId")]
        channel_ids = list({it["snippet"]["channelId"] for it in items if it.get("snippet", {}).get("channelId")})
        if not video_ids:
            return []

        vstats_resp = client.get(
            f"{base}/videos",
            params={"part": "statistics,snippet", "id": ",".join(video_ids), "key": api_key},
        )
        vstats_resp.raise_for_status()
        cstats_resp = client.get(
            f"{base}/channels",
            params={"part": "statistics", "id": ",".join(channel_ids), "key": api_key},
        )
        cstats_resp.raise_for_status()

        subs_map = {
            c["id"]: max(1, int(c.get("statistics", {}).get("subscriberCount", 1)))
            for c in cstats_resp.json().get("items", [])
        }
        for v in vstats_resp.json().get("items", []):
            snip = v.get("snippet", {})
            stats = v.get("statistics", {})
            views = int(stats.get("viewCount", 0))
            subs = subs_map.get(snip.get("channelId", ""), 10_000)
            ratio = views / subs
            title = snip.get("title", "").strip()
            if not title:
                continue
            signals.append(
                RawSignal(
                    signal_id=_make_id("youtube", v["id"]),
                    source="youtube_outliers",
                    title=title,
                    summary=f"YouTube outlier: {views:,} views on {subs:,} subs ({ratio:.1f}x ratio).",
                    url=f"https://www.youtube.com/watch?v={v['id']}",
                    raw_velocity=round(min(10.0, views / 25_000.0), 2),
                    outlier_ratio=round(min(15.0, max(1.0, ratio)), 2),
                    data_verifiability=0.75,
                    saturation_score=0.55,
                    tags=_extract_tags(title),
                )
            )
    return signals


def get_offline_seed_signals() -> list[RawSignal]:
    """Curated realistic seed signals for offline mode and deterministic tests."""
    seeds = [
        (
            "US Housing Affordability Gap Hits Record High Against Median Income",
            "Mortgage payments surged 74% since 2019 while median household income rose only 18%.",
            5.4,
            4.2,
            0.95,
            0.42,
            ["housing", "mortgage", "affordability", "income", "inflation"],
        ),
        (
            "Why TSMC Arizona Fab Costs Doubled While GPU Demand Skyrocketed",
            "Semiconductor supply chain bottlenecks and AI accelerator capex surge across cloud hyperscalers.",
            4.9,
            3.8,
            0.90,
            0.40,
            ["semiconductor", "tsmc", "gpu", "ai", "cloud"],
        ),
        (
            "Commercial Real Estate Office Debt Wall Hits $950B Maturities",
            "Regional banks face rising vacancy rates and refinancing shock across major US metros.",
            4.5,
            3.4,
            0.88,
            0.38,
            ["real estate", "debt", "banks", "earnings", "credit"],
        ),
        (
            "Celebrity Drama TikTok Dance Challenge Goes Viral",
            "Short-form entertainment clip trending among teen audiences.",
            8.0,
            5.0,
            0.20,
            0.90,
            ["celebrity", "gossip", "memes", "tiktok"],
        ),
    ]
    return [
        RawSignal(
            signal_id=_make_id("seed", title),
            source="offline_seed",
            title=title,
            summary=summary,
            raw_velocity=vel,
            outlier_ratio=out,
            data_verifiability=ver,
            saturation_score=sat,
            tags=tags,
        )
        for title, summary, vel, out, ver, sat, tags in seeds
    ]


def collect_live_signals(youtube_api_key: str = "") -> list[RawSignal]:
    """Collect signals from live free public APIs with graceful per-source fallback."""
    collected: list[RawSignal] = []
    for fetcher in (fetch_hackernews_rising, fetch_wikimedia_spikes):
        try:
            collected.extend(fetcher())
        except Exception:
            continue

    if youtube_api_key:
        try:
            collected.extend(fetch_youtube_outliers(youtube_api_key))
        except Exception:
            pass

    if not collected:
        collected.extend(get_offline_seed_signals())
    return collected
