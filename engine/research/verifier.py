"""Deterministic Python research, live FRED/BLS verification, Search Grounding, and per-claim provenance."""

from __future__ import annotations

import hashlib
import html as html_lib
import json
import math
import re
from dataclasses import dataclass, field
from html.parser import HTMLParser
from pathlib import Path
from typing import Callable

import httpx
from pydantic import BaseModel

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

_BROWSER_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
    ),
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "en-US,en;q=0.9",
}

_SKIP_HTML_TAGS = frozenset({"script", "style", "noscript", "svg", "head", "iframe", "template"})
_BLOCK_HTML_TAGS = frozenset({
    "p", "div", "section", "article", "header", "footer", "aside", "main",
    "li", "ul", "ol", "tr", "td", "th", "table", "blockquote", "pre",
    "h1", "h2", "h3", "h4", "h5", "h6", "br", "hr", "dt", "dd", "figcaption",
})

_BLOCKED_INTERSTITIAL_MARKERS = (
    "just a moment...",
    "enable javascript and cookies to continue",
    "attention required! | cloudflare",
    "checking your browser before accessing",
    "pardon our interruption",
    "verify you are human",
    "please verify you are a human",
    "access denied",
    "request blocked",
    "403 forbidden",
    "subscribe to continue reading",
    "to continue reading this article",
    "sign in to continue reading",
)

_EVIDENCE_STOPWORDS = frozenset({
    "the", "and", "for", "with", "that", "this", "from", "into", "about", "over",
    "were", "was", "are", "been", "have", "has", "had", "not", "but", "all",
    "any", "can", "did", "does", "its", "more", "most", "out", "per", "than",
    "their", "them", "then", "there", "these", "they", "those", "through",
    "under", "while", "between", "during", "since", "after", "before", "across",
    "rose", "jumped", "climbed", "surged", "increased", "raised", "posted",
    "reported", "found", "added", "adds", "hit", "reached", "average", "total",
    "percent", "percentage", "usd", "dollars", "dollar", "million", "billion",
    "trillion", "thousand", "pts", "points", "late", "early", "year", "years",
    "annual", "monthly", "new", "high", "record", "costs", "cost", "rates", "rate",
})

_ABBREV_END_RE = re.compile(
    r"(?:U\.S\.|U\.K\.|Mr\.|Mrs\.|Ms\.|Dr\.|Inc\.|Corp\.|Ltd\.|Co\.|St\.|vs\.|No\.|Jan\.|Feb\.|Mar\.|Apr\.|Jun\.|Jul\.|Aug\.|Sep\.|Sept\.|Oct\.|Nov\.|Dec\.|J\.D\.)$"
)


class _EvidenceQuoteCandidate(BaseModel):
    """Structured LLM fallback response; ALWAYS verified in Python before acceptance."""

    quote: str = ""


@dataclass
class EvidenceFailure:
    """Single claim that failed grounded evidence_quote verification."""

    claim_id: str
    kind: str  # "fact" | "mechanism"
    source_url: str
    reason: str  # "missing_url" | "blocked" | "fetch_error" | "missing_claim" | "non_verbatim_llm"
    detail: str
    remediation: str


@dataclass
class EvidenceVerificationReport:
    """Summary of grounded evidence_quote verification across a FactGraph."""

    verified: list[str] = field(default_factory=list)
    skipped_code_verified: list[str] = field(default_factory=list)
    failures: list[EvidenceFailure] = field(default_factory=list)
    urls_fetched: list[str] = field(default_factory=list)
    urls_from_cache: list[str] = field(default_factory=list)
    urls_from_snapshot: list[str] = field(default_factory=list)

    @property
    def ok(self) -> bool:
        return len(self.failures) == 0


class EvidenceVerificationError(RuntimeError):
    """Raised when one or more web-grounded claims lack a verbatim evidence_quote from their source."""

    def __init__(self, report: EvidenceVerificationReport) -> None:
        self.report = report
        lines = [
            f"Evidence verification failed for {len(report.failures)} claim(s) "
            f"({len(report.verified)} verified, {len(report.skipped_code_verified)} code-verified):"
        ]
        for f in report.failures:
            lines.append(
                f"  - [{f.claim_id}] ({f.reason}) {f.detail} | URL: {f.source_url or '(none)'} "
                f"-> {f.remediation}"
            )
        super().__init__("\n".join(lines))


class _PlainTextHTMLParser(HTMLParser):
    """Zero-dependency HTML -> readable plain text extractor preserving block boundaries."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self._skip_depth = 0
        self._parts: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        t = tag.lower()
        if t in _SKIP_HTML_TAGS:
            self._skip_depth += 1
            return
        if self._skip_depth == 0 and t in _BLOCK_HTML_TAGS:
            self._parts.append("\n")

    def handle_endtag(self, tag: str) -> None:
        t = tag.lower()
        if t in _SKIP_HTML_TAGS:
            self._skip_depth = max(0, self._skip_depth - 1)
            return
        if self._skip_depth == 0:
            self._parts.append("\n" if t in _BLOCK_HTML_TAGS else " ")

    def handle_data(self, data: str) -> None:
        if self._skip_depth == 0 and data:
            self._parts.append(data)

    def get_text(self) -> str:
        raw = "".join(self._parts)
        raw = html_lib.unescape(raw).replace("\u00a0", " ")
        lines = [re.sub(r"[ \t\r\f\v]+", " ", ln).strip() for ln in raw.splitlines()]
        non_empty = [ln for ln in lines if ln]
        return "\n".join(non_empty)


def extract_plain_text(raw: str) -> str:
    """Extract clean readable plain text from HTML or plain text without external dependencies."""
    if not raw:
        return ""
    if "<" in raw and ">" in raw:
        parser = _PlainTextHTMLParser()
        try:
            parser.feed(raw)
            parser.close()
            text = parser.get_text()
            if text:
                return text
        except Exception:
            pass
    cleaned = html_lib.unescape(raw).replace("\u00a0", " ")
    lines = [re.sub(r"[ \t\r\f\v]+", " ", ln).strip() for ln in cleaned.splitlines()]
    return "\n".join(ln for ln in lines if ln)


def _norm_ws(text: str) -> str:
    return " ".join((text or "").split())


def is_verbatim_substring(quote: str, page_text: str) -> bool:
    """Strict Python certification: quote must appear verbatim inside page_text (whitespace-normalized)."""
    nq = _norm_ws(quote)
    np = _norm_ws(page_text)
    if len(nq) < 12 or not np:
        return False
    return nq in np


def _url_hash(url: str) -> str:
    return hashlib.sha256(url.strip().encode("utf-8")).hexdigest()[:16]


def _detect_blocked_page(status_code: int, raw_body: str, plain_text: str) -> str | None:
    if status_code >= 400:
        return f"HTTP {status_code}"
    low_plain = plain_text.lower()
    title_match = re.search(r"<title[^>]*>(.*?)</title>", raw_body or "", re.IGNORECASE | re.DOTALL)
    low_title = html_lib.unescape(title_match.group(1)).lower().strip() if title_match else ""
    if any(m in low_title for m in ("just a moment", "access denied", "attention required", "403 forbidden")):
        return f"blocked interstitial (title='{low_title[:60]}')"
    if len(plain_text) < 2500:
        for marker in _BLOCKED_INTERSTITIAL_MARKERS:
            if marker in low_plain:
                return f"blocked/paywall interstitial ('{marker}')"
    if not plain_text.strip():
        return "empty response body"
    return None


def _fetch_url_httpx(url: str, timeout: float = 15.0) -> tuple[int, str]:
    with httpx.Client(follow_redirects=True, timeout=timeout, headers=_BROWSER_HEADERS) as client:
        resp = client.get(url)
        return resp.status_code, resp.text


@dataclass
class _NumericAnchor:
    raw: str
    value: float
    is_pct: bool = False
    scale: str = ""  # "billion" | "million" | "thousand" | ""


def _parse_numeric_anchors(text: str, unit_hint: str = "") -> list[_NumericAnchor]:
    """Extract structured numeric anchors from a value/key_stat/claim string."""
    anchors: list[_NumericAnchor] = []
    unit_low = (unit_hint or "").lower()
    seen_keys: set[tuple[str, bool, str]] = set()

    pattern = re.compile(
        r"(\$)?\s*([+-]?\d{1,3}(?:,\d{3})+|[+-]?\d+(?:\.\d+)?)\s*"
        r"(%|percent|billion|million|thousand|trillion|b\b|m\b|k\b)?",
        re.IGNORECASE,
    )
    for m in pattern.finditer(text or ""):
        num_clean = m.group(2).lstrip("+").replace(",", "")
        try:
            val = float(num_clean)
        except ValueError:
            continue
        suffix = (m.group(3) or "").lower().strip()
        is_pct = suffix in {"%", "percent"} or ("%" in unit_low or "percent" in unit_low)
        scale = ""
        if suffix in {"billion", "b"} or "billion" in unit_low:
            scale = "billion"
        elif suffix in {"million", "m"} or "million" in unit_low:
            scale = "million"
        elif suffix in {"thousand", "k"} or "thousand" in unit_low:
            scale = "thousand"
        key = (num_clean, is_pct, scale)
        if key not in seen_keys:
            seen_keys.add(key)
            anchors.append(_NumericAnchor(raw=num_clean, value=val, is_pct=is_pct, scale=scale))

    # Drop bare 4-digit calendar years when at least one non-year metric anchor exists
    non_years = [
        a for a in anchors
        if not (not a.is_pct and not a.scale and "." not in a.raw and 1900 <= a.value <= 2099)
    ]
    return non_years if non_years else anchors


def _anchor_matches_sentence(anchor: _NumericAnchor, sentence: str) -> bool:
    """Check whether a sentence contains the numeric anchor with exact digits and unit/scale."""
    raw = anchor.raw.lstrip("-")
    variants: set[str] = {raw}
    # Comma-formatted variant for >= 1000 (e.g. 31537 -> 31,537)
    try:
        fval = abs(float(raw))
        if "." not in raw and fval >= 1000:
            variants.add(f"{int(round(fval)):,}")
        elif raw.endswith(".0"):
            int_str = raw[:-2]
            variants.add(int_str)
            if fval >= 1000:
                variants.add(f"{int(round(fval)):,}")
                variants.add(f"{int(round(fval)):,}.0")
        elif fval >= 1000 and "." in raw:
            int_part, frac_part = raw.split(".", 1)
            variants.add(f"{int(int_part):,}.{frac_part}")
    except ValueError:
        pass

    num_alt = "|".join(re.escape(v) for v in sorted(variants, key=len, reverse=True))
    num_re = re.compile(rf"(?<![\d.])(?:{num_alt})(?!\d)(?!\.\d)")
    if not num_re.search(sentence):
        return False

    sent_low = sentence.lower()
    if anchor.scale == "billion":
        if not re.search(rf"(?:billion|\$\s*(?:{num_alt})\s*b\b)", sent_low):
            return False
    elif anchor.scale == "million":
        if not re.search(rf"(?:million|\$\s*(?:{num_alt})\s*m\b)", sent_low):
            return False

    if anchor.is_pct:
        # Require explicit % / percent near the figure so "55 days" doesn't match "55 percent"
        if "%" not in sentence and "percent" not in sent_low:
            return False

    return True


def _extract_context_tokens(texts: list[str]) -> set[str]:
    tokens: set[str] = set()
    for t in texts:
        for tok in re.findall(r"[A-Za-z][A-Za-z0-9&-]{2,}", t or ""):
            low = tok.lower().strip("-")
            if len(low) >= 3 and low not in _EVIDENCE_STOPWORDS:
                tokens.add(low)
    return tokens


def _split_sentences(plain_text: str) -> list[str]:
    """Split extracted plain text into verbatim sentences preserving decimals and abbreviations."""
    sentences: list[str] = []
    for para in plain_text.splitlines():
        para_clean = _norm_ws(para)
        if not para_clean:
            continue
        # Walk sentence boundaries carefully
        start = 0
        for m in re.finditer(r"([.!?])\s+(?=[A-Z0-9$\"“‘(])", para_clean):
            end_idx = m.end(1)
            prefix = para_clean[start:end_idx]
            if m.group(1) == "." and _ABBREV_END_RE.search(prefix):
                continue
            cand = prefix.strip()
            if cand:
                sentences.append(cand)
            start = m.end()
        tail = para_clean[start:].strip()
        if tail:
            sentences.append(tail)
    return sentences


def find_evidence_quote(
    claim_text: str,
    page_text: str,
    value_hint: str = "",
    unit_hint: str = "",
    entities: list[str] | None = None,
    llm: LLMProvider | None = None,
) -> tuple[str | None, str]:
    """Locate a verbatim evidence_quote in page_text for a claim.

    Returns (quote_or_none, status_tag) where status_tag is one of:
    'deterministic', 'llm_verified', 'non_verbatim_llm', 'not_found'.
    """
    if not page_text.strip():
        return None, "not_found"

    primary_anchors = _parse_numeric_anchors(value_hint, unit_hint=unit_hint)
    if not primary_anchors:
        primary_anchors = _parse_numeric_anchors(claim_text, unit_hint=unit_hint)
    claim_anchors = _parse_numeric_anchors(claim_text, unit_hint=unit_hint)
    context_tokens = _extract_context_tokens([claim_text, *(entities or [])])

    sentences = _split_sentences(page_text)
    best_quote: str | None = None
    best_score = -1.0

    for sent in sentences:
        if len(sent) < 15:
            continue
        if primary_anchors:
            if not any(_anchor_matches_sentence(a, sent) for a in primary_anchors):
                continue
        sent_tokens = _extract_context_tokens([sent])
        overlap = len(context_tokens & sent_tokens)
        if context_tokens and overlap == 0:
            continue
        if not primary_anchors and overlap < min(2, len(context_tokens)):
            continue
        if not is_verbatim_substring(sent, page_text):
            continue

        matched_primary = sum(1 for a in primary_anchors if _anchor_matches_sentence(a, sent))
        matched_extra = sum(1 for a in claim_anchors if _anchor_matches_sentence(a, sent))
        length_penalty = 0.0 if 30 <= len(sent) <= 450 else -0.5
        score = matched_primary * 5.0 + matched_extra * 2.0 + overlap * 1.5 + length_penalty
        if score > best_score:
            best_score = score
            best_quote = sent

    if best_quote is not None:
        return best_quote, "deterministic"

    # Optional LLM_FAST_MODEL fallback to pinpoint a candidate quote from long text;
    # Python strictly certifies verbatim substring membership and anchors before acceptance.
    if llm is not None and llm.name != "demo":
        excerpt = page_text[:24000]
        try:
            cand = llm.complete_json(
                system_prompt=(
                    "You are a strict fact-checking extractor. Copy ONE verbatim sentence or clause "
                    "character-for-character from the provided source text that directly proves the claim. "
                    "Do not paraphrase, edit, or invent any word or number. Return empty string if absent."
                ),
                user_prompt=(
                    f"Claim: {claim_text}\n"
                    f"Key value: {value_hint} {unit_hint}\n"
                    f"Entities: {', '.join(entities or [])}\n\n"
                    f"Source Text:\n{excerpt}"
                ),
                schema=_EvidenceQuoteCandidate,
            )
            raw_quote = _norm_ws(cand.quote)
        except Exception:
            raw_quote = ""

        if raw_quote:
            if not is_verbatim_substring(raw_quote, page_text):
                return None, "non_verbatim_llm"
            if primary_anchors and not any(_anchor_matches_sentence(a, raw_quote) for a in primary_anchors):
                return None, "non_verbatim_llm"
            sent_tokens = _extract_context_tokens([raw_quote])
            if context_tokens and not (context_tokens & sent_tokens):
                return None, "non_verbatim_llm"
            return raw_quote, "llm_verified"

    return None, "not_found"


def _load_local_snapshot(sources_dir: Path | None, claim_id: str, url: str) -> tuple[str | None, Path | None]:
    if sources_dir is None:
        return None, None
    uhash = _url_hash(url) if url else ""
    candidates: list[Path] = [
        sources_dir / f"{claim_id}.html",
        sources_dir / f"{claim_id}.txt",
    ]
    if uhash:
        candidates.extend([sources_dir / f"{uhash}.html", sources_dir / f"{uhash}.txt"])
    for path in candidates:
        if path.exists() and path.is_file():
            return path.read_text(encoding="utf-8", errors="replace"), path
    return None, None


def verify_dossier_evidence(
    facts: FactGraph,
    sources_dir: Path | None = None,
    llm: LLMProvider | None = None,
    fail_fast: bool = True,
    fetcher: Callable[[str], tuple[int, str]] | None = None,
    timeout: float = 15.0,
) -> tuple[FactGraph, EvidenceVerificationReport]:
    """Verify every non-code-verified FactItem and MechanismNode against its fetched source_url.

    Fetches each unique URL at most once (persisted under sources_dir if given), extracts plain text,
    locates a verbatim evidence_quote, and fails loudly on missing/mismatched claims or blocked fetches.
    """
    report = EvidenceVerificationReport()
    fetch_fn = fetcher or (lambda u: _fetch_url_httpx(u, timeout=timeout))
    # In-memory URL cache for this verification run: url -> (plain_text | None, err_reason | None, err_detail | None)
    url_cache: dict[str, tuple[str | None, str | None, str | None]] = {}

    sources_hint = str(sources_dir) if sources_dir is not None else "episodes/<slug>/_sources"

    def _get_page_text(claim_id: str, url: str) -> tuple[str | None, str | None, str | None]:
        # 1. Local producer snapshot override (<claim_id>.html/.txt or <url_hash>.html/.txt)
        snap_raw, snap_path = _load_local_snapshot(sources_dir, claim_id, url)
        if snap_raw is not None:
            if url and url not in report.urls_from_snapshot:
                report.urls_from_snapshot.append(url)
            elif snap_path and str(snap_path) not in report.urls_from_snapshot:
                report.urls_from_snapshot.append(str(snap_path))
            return extract_plain_text(snap_raw), None, None

        clean_url = (url or "").strip()
        if not clean_url:
            return None, "missing_url", "No source_url provided for web-grounded claim."

        # 2. Per-run in-memory cache
        if clean_url in url_cache:
            return url_cache[clean_url]

        # 3. Per-episode disk cache (<url_hash>.cache.json)
        uhash = _url_hash(clean_url)
        cache_file = (sources_dir / f"{uhash}.cache.json") if sources_dir is not None else None
        if cache_file is not None and cache_file.exists():
            try:
                cached = json.loads(cache_file.read_text(encoding="utf-8"))
                cached_text = str(cached.get("plain_text", ""))
                if cached_text:
                    report.urls_from_cache.append(clean_url)
                    res = (cached_text, None, None)
                    url_cache[clean_url] = res
                    return res
            except Exception:
                pass

        # 4. Single live fetch
        try:
            status_code, body = fetch_fn(clean_url)
        except Exception as exc:
            res = (None, "fetch_error", f"Network/fetch error: {exc}")
            url_cache[clean_url] = res
            return res

        plain = extract_plain_text(body)
        blocked_reason = _detect_blocked_page(status_code, body, plain)
        if blocked_reason is not None:
            res = (None, "blocked", f"Blocked fetch ({blocked_reason})")
            url_cache[clean_url] = res
            return res

        report.urls_fetched.append(clean_url)
        if cache_file is not None:
            cache_file.parent.mkdir(parents=True, exist_ok=True)
            cache_file.write_text(
                json.dumps(
                    {"url": clean_url, "status_code": status_code, "plain_text": plain},
                    ensure_ascii=False,
                    indent=2,
                ),
                encoding="utf-8",
            )
        res = (plain, None, None)
        url_cache[clean_url] = res
        return res

    updated_facts: list[FactItem] = []
    for fact in facts.facts:
        if fact.verified_by_code:
            report.skipped_code_verified.append(fact.id)
            updated_facts.append(fact)
            continue

        page_text, err_reason, err_detail = _get_page_text(fact.id, fact.source_url)
        uhash = _url_hash(fact.source_url) if fact.source_url else fact.id
        remediation = (
            f"Swap source_url to an accessible primary source OR save the page snapshot to "
            f"'{sources_hint}/{fact.id}.html' (or '{sources_hint}/{uhash}.html')."
        )
        if err_reason is not None or page_text is None:
            report.failures.append(
                EvidenceFailure(
                    claim_id=fact.id,
                    kind="fact",
                    source_url=fact.source_url,
                    reason=err_reason or "fetch_error",
                    detail=err_detail or "Unable to fetch source page.",
                    remediation=remediation,
                )
            )
            updated_facts.append(fact)
            continue

        quote, status = find_evidence_quote(
            claim_text=fact.claim,
            page_text=page_text,
            value_hint=str(fact.value),
            unit_hint=fact.unit,
            entities=[fact.source_name],
            llm=llm,
        )
        if quote is None:
            reason = "non_verbatim_llm" if status == "non_verbatim_llm" else "missing_claim"
            detail = (
                "LLM fallback returned a quote that is not a verbatim substring (or lacks the claim anchor) in the fetched page."
                if reason == "non_verbatim_llm"
                else f"Fetched page does not contain a verbatim sentence supporting '{fact.value} {fact.unit}' / '{fact.claim[:90]}'."
            )
            report.failures.append(
                EvidenceFailure(
                    claim_id=fact.id,
                    kind="fact",
                    source_url=fact.source_url,
                    reason=reason,
                    detail=detail,
                    remediation=remediation,
                )
            )
            updated_facts.append(fact)
            continue

        report.verified.append(fact.id)
        updated_facts.append(fact.model_copy(update={"evidence_quote": quote}))

    updated_mechanisms: list[MechanismNode] = []
    for mech in facts.mechanisms:
        page_text, err_reason, err_detail = _get_page_text(mech.id, mech.source_url)
        uhash = _url_hash(mech.source_url) if mech.source_url else mech.id
        remediation = (
            f"Swap source_url to an accessible primary source OR save the page snapshot to "
            f"'{sources_hint}/{mech.id}.html' (or '{sources_hint}/{uhash}.html')."
        )
        if err_reason is not None or page_text is None:
            report.failures.append(
                EvidenceFailure(
                    claim_id=mech.id,
                    kind="mechanism",
                    source_url=mech.source_url,
                    reason=err_reason or "fetch_error",
                    detail=err_detail or "Unable to fetch source page.",
                    remediation=remediation,
                )
            )
            updated_mechanisms.append(mech)
            continue

        quote, status = find_evidence_quote(
            claim_text=f"{mech.title}. {mech.summary}",
            page_text=page_text,
            value_hint=mech.key_stat,
            unit_hint="",
            entities=[*mech.named_entities, mech.source_name],
            llm=llm,
        )
        if quote is None:
            reason = "non_verbatim_llm" if status == "non_verbatim_llm" else "missing_claim"
            detail = (
                "LLM fallback returned a quote that is not a verbatim substring (or lacks the mechanism anchor) in the fetched page."
                if reason == "non_verbatim_llm"
                else f"Fetched page does not contain a verbatim sentence supporting mechanism '{mech.title}' ({mech.key_stat})."
            )
            report.failures.append(
                EvidenceFailure(
                    claim_id=mech.id,
                    kind="mechanism",
                    source_url=mech.source_url,
                    reason=reason,
                    detail=detail,
                    remediation=remediation,
                )
            )
            updated_mechanisms.append(mech)
            continue

        report.verified.append(mech.id)
        updated_mechanisms.append(mech.model_copy(update={"evidence_quote": quote}))

    updated_graph = facts.model_copy(
        update={
            "facts": updated_facts,
            "mechanisms": updated_mechanisms,
        }
    )
    if fail_fast and not report.ok:
        raise EvidenceVerificationError(report)
    return updated_graph, report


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
    sources_dir: Path | None = None,
    verify_evidence: bool = True,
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

    graph = FactGraph(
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
    if verify_evidence:
        graph, _ = verify_dossier_evidence(
            graph,
            sources_dir=sources_dir,
            llm=llm,
            fail_fast=True,
        )
    return graph
