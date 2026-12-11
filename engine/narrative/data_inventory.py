"""Deterministic data inventory: the only numbers a data beat may put on screen.

Every `data_chart` / `stat_callout` beat names exactly what it shows with a `Data:` line in
`03_script.md`. Refs come from this inventory, which is built from `01_dossier.json` alone, so a
chart or stat can never fall back to another beat's numbers.

Ref grammar (one per beat; whitespace-tolerant):
    line:<series_id>                 single time series, indexed to first period = 100
    line:<series_id>@<label>         same, drawn up to <label> and marked there
    line:<series_id>@<label>..       same, zoomed from <label> to the end
    line:<a> + line:<b>              two time series on one indexed axis
    bars:<series_id>                 ranked comparison bars
    stat:<fact_or_mechanism_id>      single figure from a dossier fact or mechanism key stat
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Literal

from engine.models import ChartSeries, FactGraph, ShotType

DataKind = Literal["line", "bars", "stat"]

# A time series may back at most this many beats (each with a different emphasis).
MAX_USES_PER_SERIES = 2

_NUM_RE = re.compile(r"\d[\d,]*(?:\.\d+)?")
_MONEY_RE = re.compile(
    r"(?P<cur>\$)?\s*(?P<num>\d[\d,]*(?:\.\d+)?)\s*(?P<scale>trillion|billion|million|thousand|%|percent)?"
    r"(?:\s*(?:to|–|-)\s*\$?\s*(?P<num2>\d[\d,]*(?:\.\d+)?)\s*(?P<scale2>trillion|billion|million|thousand|%|percent)?)?",
    re.IGNORECASE,
)
_SCALE_SHORT = {"trillion": "T", "billion": "B", "million": "M", "thousand": "K"}


@dataclass
class DataItem:
    ref: str
    kind: DataKind
    label: str
    display: str
    numbers: list[str]
    source_name: str = ""
    source_url: str = ""
    dataset_or_date: str = ""
    series: ChartSeries | None = None


@dataclass
class DataRef:
    """One parsed `Data:` line."""

    raw: str
    kind: DataKind | None = None
    ids: list[str] = field(default_factory=list)
    anchor: str = ""
    zoom: bool = False
    error: str = ""

    @property
    def refs(self) -> list[str]:
        return [f"{self.kind}:{i}" for i in self.ids] if self.kind else []

    @property
    def key(self) -> str:
        """Identity of what appears on screen; two beats may never share a key."""
        suffix = f"@{self.anchor}{'..' if self.zoom else ''}" if self.anchor else ""
        return " + ".join(self.refs) + suffix


def _is_time_series(s: ChartSeries) -> bool:
    return bool(s.labels) and all(re.fullmatch(r"\d{4}(?:[-/]\d{1,2})?(?:[-/]\d{1,2})?", lbl.strip()) for lbl in s.labels)


def _core_numbers(text: str) -> list[str]:
    return [n.replace(",", "") for n in _NUM_RE.findall(text)]


def _fmt_num(raw: str) -> str:
    clean = raw.replace(",", "")
    if re.fullmatch(r"\d{5,}", clean):
        return f"{int(clean):,}"
    return raw


def format_fact_display(value: float | str, unit: str) -> str:
    """Render a dossier value exactly as given: never invents a sign, scale, or rounding."""
    v = str(value).strip()
    u = (unit or "").strip()
    if re.search(r"[%$€£]", v) or not u:
        return v
    ul = u.lower()
    if ul in {"%", "percent", "pct"}:
        return f"{v}%"
    if ul in {"usd", "$", "dollars"}:
        return f"${_fmt_num(v)}"
    if ul in {"pts", "points"}:
        return f"{v} pts"
    return f"{v} {u}"


def _compact_key_stat(text: str) -> str:
    m = _MONEY_RE.search(text)
    if not m:
        return text.strip()

    def one(cur: str | None, num: str, scale: str | None) -> str:
        sc = (scale or "").lower()
        if sc in {"%", "percent"}:
            return f"{num}%"
        short = _SCALE_SHORT.get(sc, "")
        return f"{cur or ''}{_fmt_num(num)}{short}"

    first = one(m.group("cur"), m.group("num"), m.group("scale") or m.group("scale2"))
    if m.group("num2"):
        second = one(m.group("cur"), m.group("num2"), m.group("scale2"))
        return f"{first}–{second}"
    return first


def build_data_inventory(facts: FactGraph) -> dict[str, DataItem]:
    """Every chartable or quotable number in the dossier, keyed by ref."""
    inv: dict[str, DataItem] = {}
    seen_series_ids: set[str] = set()

    for s in facts.series:
        if not s.labels or not s.values:
            continue
        multi = "," in (s.series_id or "")
        if _is_time_series(s) and not multi:
            key = (s.series_id or s.id).upper()
            if key in seen_series_ids:
                continue
            seen_series_ids.add(key)
            pct = f"{s.total_pct_change:+.1f}%" if s.total_pct_change is not None else ""
            inv[f"line:{s.id}"] = DataItem(
                ref=f"line:{s.id}",
                kind="line",
                label=s.title,
                display=f"{s.labels[0]}–{s.labels[-1]}" + (f", {pct} total" if pct else ""),
                numbers=[],
                source_name=s.source_name,
                source_url=s.source_url,
                dataset_or_date=s.dataset_or_date or f"{s.labels[0]}–{s.labels[-1]}",
                series=s,
            )
        elif not _is_time_series(s):
            inv[f"bars:{s.id}"] = DataItem(
                ref=f"bars:{s.id}",
                kind="bars",
                label=s.title,
                display="; ".join(f"{lbl} {val:g}{s.unit or ''}" for lbl, val in zip(s.labels, s.values)),
                numbers=[],
                source_name=s.source_name,
                source_url=s.source_url,
                dataset_or_date=s.dataset_or_date,
                series=s,
            )

    for f in facts.facts:
        display = format_fact_display(f.value, f.unit)
        inv[f"stat:{f.id}"] = DataItem(
            ref=f"stat:{f.id}",
            kind="stat",
            label=f.claim,
            display=display,
            numbers=_core_numbers(display),
            source_name=f.source_name,
            source_url=f.source_url,
            dataset_or_date=f.dataset_or_date,
        )

    for m in facts.mechanisms:
        if not m.key_stat or not _NUM_RE.search(m.key_stat):
            continue
        display = _compact_key_stat(m.key_stat)
        inv[f"stat:{m.id}"] = DataItem(
            ref=f"stat:{m.id}",
            kind="stat",
            label=m.key_stat,
            display=display,
            numbers=_core_numbers(m.key_stat.split(" in ")[0]) or _core_numbers(display),
            source_name=m.source_name,
            source_url=m.source_url,
            dataset_or_date=m.dataset_or_date,
        )
    return inv


def parse_data_ref(raw: str) -> DataRef:
    text = (raw or "").strip()
    ref = DataRef(raw=text)
    if not text:
        ref.error = "missing `Data:` line"
        return ref
    anchor = ""
    zoom = False
    if "@" in text:
        text, anchor = text.split("@", 1)
        anchor = anchor.strip()
        if anchor.endswith(".."):
            zoom = True
            anchor = anchor[:-2].strip()
    parts = [p.strip() for p in text.split("+") if p.strip()]
    kinds: set[str] = set()
    for p in parts:
        if ":" not in p:
            ref.error = f"malformed ref '{p}' (expected kind:id)"
            return ref
        k, i = p.split(":", 1)
        kinds.add(k.strip().lower())
        ref.ids.append(i.strip())
    if len(kinds) != 1 or next(iter(kinds)) not in {"line", "bars", "stat"}:
        ref.error = f"unknown or mixed ref kinds in '{raw}'"
        return ref
    ref.kind = next(iter(kinds))  # type: ignore[assignment]
    ref.anchor = anchor
    ref.zoom = zoom
    if ref.kind != "line" and (len(ref.ids) > 1 or anchor):
        ref.error = f"only `line:` refs may combine (+) or anchor (@): '{raw}'"
    elif len(ref.ids) > 2:
        ref.error = f"at most two lines per chart: '{raw}'"
    return ref


_SHOT_KINDS: dict[ShotType, set[str]] = {
    ShotType.DATA_CHART: {"line", "bars"},
    ShotType.STAT_CALLOUT: {"stat"},
}


def check_beat_ref(
    shot: ShotType,
    raw: str,
    inv: dict[str, DataItem],
) -> tuple[DataRef, list[DataItem], str]:
    """Validate one beat's ref against its shot type and the inventory; returns (ref, items, error)."""
    ref = parse_data_ref(raw)
    if ref.error:
        return ref, [], ref.error
    allowed = _SHOT_KINDS.get(shot, set())
    if ref.kind not in allowed:
        return ref, [], f"`{shot.value}` beats take {'/'.join(sorted(allowed))} refs, got '{ref.raw}'"
    items: list[DataItem] = []
    for r in ref.refs:
        item = inv.get(r)
        if item is None:
            return ref, [], f"unknown ref '{r}' (not in the dossier data inventory)"
        items.append(item)
    if ref.anchor and items[0].series is not None and ref.anchor not in items[0].series.labels:
        return ref, [], f"anchor '@{ref.anchor}' is not a label of {ref.refs[0]}"
    return ref, items, ""


def format_inventory_for_prompt(inv: dict[str, DataItem], used: dict[str, int] | None = None) -> str:
    used = used or {}
    lines: list[str] = []
    for kind, title in (("line", "TIME SERIES (shot=data_chart)"), ("bars", "COMPARISON BARS (shot=data_chart)"), ("stat", "SINGLE FIGURES (shot=stat_callout)")):
        rows = [it for it in inv.values() if it.kind == kind]
        if not rows:
            continue
        lines.append(f"{title}:")
        for it in rows:
            n = used.get(it.ref, 0)
            cap = MAX_USES_PER_SERIES if kind == "line" else 1
            tag = "  [USED UP — do not use]" if n >= cap else (f"  [used {n}/{cap}]" if n else "")
            src = f" — {it.source_name}" if it.source_name else ""
            if kind == "stat":
                lines.append(f"- `{it.ref}` → shows **{it.display}** ({it.label}){src}{tag}")
            else:
                lines.append(f"- `{it.ref}` → {it.label}: {it.display}{src}{tag}")
    return "\n".join(lines) if lines else "(no chartable data — use editorial_clipping / media_or_3d_hero beats only)"


def collect_used_refs(script_md: str) -> dict[str, int]:
    """How many beats already use each ref (stat/bars are single-use; lines up to MAX_USES_PER_SERIES)."""
    used: dict[str, int] = {}
    for m in re.finditer(r"^Data:\s*(.+)$", script_md, re.MULTILINE):
        for r in parse_data_ref(m.group(1)).refs:
            used[r] = used.get(r, 0) + 1
    return used


def assign_demo_data_refs(beats: list, facts: FactGraph) -> list:
    """Offline demo scripts only: give each data beat an unused ref, or make it a clipping.

    Keeps `--demo-llm` runs passing the same data gate as real scripts without inventing numbers.
    """
    from engine.models import VisualComponentType

    inv = build_data_inventory(facts)
    used: set[str] = set()
    out = []
    for b in beats:
        if b.shot_type not in _SHOT_KINDS or b.data_ref:
            out.append(b)
            continue
        kinds = _SHOT_KINDS[b.shot_type]
        item = next((it for it in inv.values() if it.kind in kinds and it.ref not in used), None)
        if item is None:
            out.append(
                b.model_copy(
                    update={
                        "shot_type": ShotType.EDITORIAL_CLIPPING,
                        "visual_component": VisualComponentType.EDITORIAL_CLIPPING,
                    }
                )
            )
            continue
        used.add(item.ref)
        update = {
            "data_ref": item.ref,
            "source_name": item.source_name or b.source_name,
            "source_url": item.source_url or b.source_url,
            "dataset_or_date": item.dataset_or_date or b.dataset_or_date,
        }
        if item.kind == "stat" and item.numbers:
            update["narration"] = f"{b.narration.rstrip()} The figure is {item.numbers[0]}."
        out.append(b.model_copy(update=update))
    return out
