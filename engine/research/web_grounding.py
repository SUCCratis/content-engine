"""Live web reporting via Gemini Search Grounding with strict per-claim provenance enforcement."""

from __future__ import annotations

from urllib.parse import urlparse

import requests
from pydantic import BaseModel, Field

from engine.llm.base import LLMProvider
from engine.models import CitedSource, FactItem, MechanismNode


class _ExtractedSource(BaseModel):
    id: str
    title: str
    publisher: str
    url: str
    date: str
    key_findings: list[str] = Field(default_factory=list)


class _ExtractedMechanism(BaseModel):
    id: str
    title: str
    summary: str
    named_entities: list[str] = Field(default_factory=list)
    key_stat: str
    source_id: str
    source_name: str
    source_url: str
    dataset_or_date: str


class _ExtractedFact(BaseModel):
    id: str
    claim: str
    value: str
    unit: str
    source_id: str
    source_name: str
    source_url: str
    dataset_or_date: str


class _GroundedExtractionSchema(BaseModel):
    """Strictly typed Gemini-compatible extraction schema (zero dict[str, Any])."""

    sources: list[_ExtractedSource] = Field(default_factory=list)
    mechanisms: list[_ExtractedMechanism] = Field(default_factory=list)
    facts: list[_ExtractedFact] = Field(default_factory=list)


_GROUNDING_REDIRECT_PREFIX = "vertexaisearch.cloud.google.com/grounding-api-redirect/"
_BROWSER_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
    )
}


def resolve_grounding_redirect(url: str, timeout: float = 5.0) -> str:
    """Follow Vertex AI Search grounding redirect URLs to clean canonical publisher URLs."""
    cleaned = (url or "").strip()
    if not cleaned or _GROUNDING_REDIRECT_PREFIX not in cleaned:
        return cleaned

    # 1. Try fast HTTP HEAD with redirect following
    try:
        head_resp = requests.head(
            cleaned,
            allow_redirects=True,
            timeout=timeout,
            headers=_BROWSER_HEADERS,
        )
        final_head = (head_resp.url or "").strip()
        if (
            final_head
            and "vertexaisearch.cloud.google.com" not in final_head
            and head_resp.status_code < 400
        ):
            return final_head
    except requests.RequestException:
        pass

    # 2. Fallback to streaming GET (handles sites rejecting HEAD with 403/405)
    try:
        with requests.get(
            cleaned,
            allow_redirects=True,
            timeout=timeout,
            stream=True,
            headers=_BROWSER_HEADERS,
        ) as get_resp:
            final_get = (get_resp.url or "").strip()
            if final_get and "vertexaisearch.cloud.google.com" not in final_get:
                return final_get
    except requests.RequestException:
        pass

    # 3. Single-hop Location header fallback if final destination timed out or blocked
    try:
        hop_resp = requests.get(
            cleaned,
            allow_redirects=False,
            timeout=timeout,
            headers=_BROWSER_HEADERS,
        )
        loc = (hop_resp.headers.get("Location") or "").strip()
        if loc.startswith("http") and "vertexaisearch.cloud.google.com" not in loc:
            return loc
    except requests.RequestException:
        pass

    return cleaned


def _host(url: str) -> str:
    try:
        return urlparse(url).netloc.lower().lstrip("www.")
    except Exception:
        return ""


def _resolve_verified_url(
    candidate_url: str,
    candidate_name: str,
    retrieved_chunks: list[dict[str, str]],
) -> str | None:
    """Enforce FactGraph boundary: URL must match a retrieved search grounding chunk."""
    if not retrieved_chunks:
        return None
    url_clean = (candidate_url or "").strip()
    exact_urls = {c["url"] for c in retrieved_chunks if c.get("url")}
    if url_clean in exact_urls:
        return url_clean

    cand_host = _host(url_clean)
    if cand_host:
        for ch in retrieved_chunks:
            if _host(ch["url"]) == cand_host:
                return ch["url"]

    # Match by publisher/title substring against retrieved grounding chunks
    name_low = (candidate_name or "").lower()
    if name_low:
        for ch in retrieved_chunks:
            title_low = ch.get("title", "").lower()
            host_low = _host(ch.get("url", ""))
            if any(tok in title_low or tok in host_low for tok in name_low.split() if len(tok) >= 4):
                return ch["url"]
    return None


def run_grounded_web_reporting(
    topic: str,
    fast_llm: LLMProvider,
) -> tuple[list[CitedSource], list[MechanismNode], list[FactItem], list[str]]:
    """Run live Google Search grounding and enforce strict per-claim provenance boundaries."""
    if fast_llm.name == "demo":
        return [], [], [], []

    q1 = (
        f"Investigate: {topic}. Find concrete recent industry reports, named company financial "
        "results (e.g. underwriting losses, combined ratios, state regulatory rate-filing lags), "
        "specific years, and exact cited figures."
    )
    q2 = (
        f"Investigate the concrete physical and operational mechanisms behind: {topic}. "
        "Find named studies (e.g. AAA, CCC Intelligent Solutions, IIHS, J.D. Power, SEC filings), "
        "named vehicle/product repair examples, itemized part/calibration costs, and litigation or supply drivers."
    )

    prose_parts: list[str] = []
    all_chunks: list[dict[str, str]] = []
    seen_urls: set[str] = set()

    for q in (q1, q2):
        text, chunks = fast_llm.search_grounded(q)
        if text:
            prose_parts.append(text)
        for ch in chunks:
            raw_u = ch.get("url", "").strip()
            if not raw_u:
                continue
            u = resolve_grounding_redirect(raw_u)
            if u and u not in seen_urls:
                seen_urls.add(u)
                all_chunks.append({**ch, "url": u})

    if not prose_parts or not all_chunks:
        return [], [], [], ["Search grounding returned no verifiable web chunks."]

    chunks_block = "\n".join(
        f"- [{i + 1}] {ch['title']} | {ch['url']}" for i, ch in enumerate(all_chunks[:15])
    )
    combined_prose = "\n\n---\n\n".join(prose_parts)

    extracted = fast_llm.complete_json(
        system_prompt=(
            "You are a strict fact-checking editor. Extract ONLY claims, named entities, "
            "and figures explicitly present in the Grounded Research Notes below. "
            "Every source, mechanism, and fact MUST use an exact URL from the Retrieved URLs list. "
            "Never invent numbers or attribute a third-party study to the Bureau of Labor Statistics."
        ),
        user_prompt=(
            f"Topic: {topic}\n\n"
            f"Retrieved Grounding URLs (use ONLY these exact URLs):\n{chunks_block}\n\n"
            f"Grounded Research Notes:\n{combined_prose}\n\n"
            "Extract:\n"
            "- 4 to 6 CitedSources with exact URLs from the list above.\n"
            "- 3 to 4 distinct MechanismNodes with named real-world companies/studies/states/vehicles, "
            "each tied to its own specific source_name, source_url, and dataset_or_date.\n"
            "- 4 to 6 concrete FactItems with exact per-claim source_name, source_url, and dataset_or_date."
        ),
        schema=_GroundedExtractionSchema,
    )

    rejected: list[str] = []
    verified_sources: list[CitedSource] = []
    source_map: dict[str, CitedSource] = {}

    for src in extracted.sources[:8]:
        verified_url = _resolve_verified_url(src.url, src.publisher or src.title, all_chunks)
        if not verified_url:
            rejected.append(f"Rejected source '{src.title}': URL '{src.url}' not in retrieved grounding chunks.")
            continue
        cs = CitedSource(
            id=src.id,
            title=src.title,
            publisher=src.publisher,
            url=verified_url,
            date=src.date,
            key_findings=src.key_findings[:4],
        )
        verified_sources.append(cs)
        source_map[src.id] = cs

    verified_mechanisms: list[MechanismNode] = []
    for mech in extracted.mechanisms:
        linked = source_map.get(mech.source_id)
        verified_url = (
            linked.url
            if linked
            else _resolve_verified_url(mech.source_url, mech.source_name, all_chunks)
        )
        if not verified_url or not mech.source_name.strip():
            rejected.append(
                f"Rejected ungrounded mechanism '{mech.title}': missing verified retrieved source URL."
            )
            continue
        verified_mechanisms.append(
            MechanismNode(
                id=mech.id,
                title=mech.title,
                summary=mech.summary,
                named_entities=mech.named_entities,
                key_stat=mech.key_stat,
                source_name=mech.source_name.strip(),
                source_url=verified_url,
                dataset_or_date=mech.dataset_or_date or (linked.date if linked else ""),
            )
        )

    verified_facts: list[FactItem] = []
    for f in extracted.facts:
        linked = source_map.get(f.source_id)
        verified_url = (
            linked.url
            if linked
            else _resolve_verified_url(f.source_url, f.source_name, all_chunks)
        )
        if not verified_url or not f.source_name.strip():
            rejected.append(
                f"Rejected ungrounded fact '{f.claim}': missing verified retrieved source URL."
            )
            continue
        verified_facts.append(
            FactItem(
                id=f.id,
                claim=f.claim,
                value=f.value,
                unit=f.unit,
                source_name=f.source_name.strip(),
                source_url=verified_url,
                dataset_or_date=f.dataset_or_date or (linked.date if linked else ""),
                verified_by_code=False,
            )
        )

    return verified_sources, verified_mechanisms, verified_facts, rejected
