"""Emergent Trend Incubator: clusters unmatched high-RPM trends and proposes new channels."""

from __future__ import annotations

import re
from collections import Counter
from pathlib import Path
from typing import Any

import numpy as np
import yaml

from engine.db import EngineDB
from engine.llm.base import LLMProvider
from engine.models import (
    ChannelAudio,
    ChannelProfile,
    ChannelRouting,
    ChannelTheme,
    Opportunity,
)

_STOP = {
    "the",
    "and",
    "for",
    "why",
    "how",
    "what",
    "with",
    "into",
    "from",
    "new",
    "hits",
    "hidden",
    "numbers",
    "behind",
    "real",
    "economics",
    "surge",
    "record",
}

_PROPOSED_PALETTES = [
    ("#F4F1EA", "#EAE4D7", "#1A1918", "#6B665E", "#CFC8B8", "#1B6B46", "#C62E24", "#B87314"),
    ("#F2F4F7", "#E4E8EF", "#14181F", "#5D6673", "#CBD2DC", "#15803D", "#DC2626", "#D97706"),
]


def _slugify(text: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "_", text.lower()).strip("_")
    return slug[:32] or "emergent_channel"


def _top_keywords(items: list[dict[str, Any]], limit: int = 4) -> list[str]:
    counts: Counter[str] = Counter()
    for it in items:
        words = re.findall(r"[a-zA-Z]{3,}", f"{it['title']} {' '.join(it['tags'])}".lower())
        for w in words:
            if w not in _STOP:
                counts[w] += 1
    return [w for w, _ in counts.most_common(limit)]


def _cosine_matrix(vecs: list[list[float]]) -> np.ndarray:
    arr = np.array(vecs, dtype=np.float64)
    norms = np.linalg.norm(arr, axis=1, keepdims=True)
    norms[norms == 0] = 1.0
    normed = arr / norms
    return normed @ normed.T


class EmergentIncubator:
    """Stores unrouted high-RPM trends, clusters them, and drafts new Channel Characters."""

    def __init__(
        self,
        db: EngineDB,
        proposed_dir: Path,
        llm: LLMProvider,
        cluster_threshold: float = 0.25,
        graduation_threshold: int = 4,
    ) -> None:
        self.db = db
        self.proposed_dir = Path(proposed_dir)
        self.proposed_dir.mkdir(parents=True, exist_ok=True)
        self.llm = llm
        self.cluster_threshold = cluster_threshold
        self.graduation_threshold = graduation_threshold

    def add(self, opp: Opportunity) -> None:
        """Embed and persist an unmatched high-RPM opportunity."""
        text = f"{opp.title}. {opp.summary} {' '.join(opp.tags)}"
        emb = self.llm.embed([text])[0]
        self.db.upsert_incubator_item(opp, emb)

    def cluster_and_graduate(self) -> list[dict[str, Any]]:
        """Cluster incubated trends and emit proposed Channel Character YAMLs on graduation."""
        items = self.db.list_incubator_items()
        if not items:
            return []

        sim_mat = _cosine_matrix([it["embedding"] for it in items])
        n = len(items)
        visited = [False] * n
        clusters: list[list[int]] = []

        for i in range(n):
            if visited[i]:
                continue
            group = [i]
            visited[i] = True
            # Connected components above cosine similarity threshold
            queue = [i]
            while queue:
                curr = queue.pop(0)
                for j in range(n):
                    if not visited[j] and sim_mat[curr, j] >= self.cluster_threshold:
                        visited[j] = True
                        group.append(j)
                        queue.append(j)
            clusters.append(group)

        assignments: dict[str, str] = {}
        summaries: list[dict[str, Any]] = []

        for idx, group in enumerate(clusters):
            group_items = [items[k] for k in group]
            keywords = _top_keywords(group_items, limit=3)
            label = " ".join(k.title() for k in keywords) or f"Emergent Cluster {idx + 1}"
            cluster_id = f"cluster_{_slugify(label)}"
            avg_rpm = round(
                sum(float(it["estimated_rpm"]) for it in group_items) / len(group_items),
                2,
            )

            for it in group_items:
                assignments[it["opportunity_id"]] = cluster_id

            status = "incubating"
            proposed_yaml_path: str | None = None
            proposed_slug: str | None = None

            if len(group_items) >= self.graduation_threshold:
                status = "graduated"
                proposed_slug = _slugify("_".join(keywords[:2]) or label)
                yaml_path = self._write_proposed_channel(
                    proposed_slug, label, keywords, group_items, avg_rpm, idx
                )
                proposed_yaml_path = str(yaml_path)

            self.db.upsert_cluster(
                cluster_id=cluster_id,
                label=label,
                item_count=len(group_items),
                avg_rpm=avg_rpm,
                status=status,
                proposed_slug=proposed_slug,
                proposed_yaml_path=proposed_yaml_path,
            )
            summaries.append(
                {
                    "cluster_id": cluster_id,
                    "label": label,
                    "count": len(group_items),
                    "avg_rpm": avg_rpm,
                    "status": status,
                    "proposed_yaml": proposed_yaml_path,
                    "sample_titles": [it["title"] for it in group_items[:3]],
                }
            )

        self.db.update_incubator_cluster_assignments(assignments)
        return summaries

    def _write_proposed_channel(
        self,
        slug: str,
        label: str,
        keywords: list[str],
        items: list[dict[str, Any]],
        avg_rpm: float,
        palette_idx: int,
    ) -> Path:
        bg, surface, ink, muted, rule, positive, danger, warning = _PROPOSED_PALETTES[
            palette_idx % len(_PROPOSED_PALETTES)
        ]
        anchors = [it["title"] for it in items[:5]]
        anchors.extend(keywords)

        profile = ChannelProfile(
            slug=slug,
            name=f"{label} Brief",
            tagline=f"Data-driven breakdowns of {label.lower()} shifts and economics.",
            editorial_lens=(
                f"Investigative visual explainers covering {label.lower()} bottlenecks, "
                "capital flows, and verifiable metrics."
            ),
            tone="Sharp, analytical, evidence-first, accessible",
            target_audience=f"Industry observers and high-intent viewers tracking {label.lower()}",
            routing=ChannelRouting(
                min_rpm=round(max(10.0, avg_rpm * 0.8), 1),
                similarity_threshold=0.22,
                anchor_topics=anchors,
                blocked_topics=["celebrity gossip", "memes"],
            ),
            theme=ChannelTheme(
                preset="print_editorial",
                bg=bg,
                surface=surface,
                ink=ink,
                muted=muted,
                rule=rule,
                positive=positive,
                danger=danger,
                warning=warning,
                paper_grain=True,
            ),
            audio=ChannelAudio(
                edge_voice="en-US-GuyNeural",
                rate="+2%",
                music_track_path="",
            ),
        )
        out_path = self.proposed_dir / f"{slug}.yaml"
        payload = profile.model_dump(mode="json")
        payload["_incubation_meta"] = {
            "graduated_from_items": len(items),
            "avg_estimated_rpm": avg_rpm,
            "starter_angles": [it["angle"] for it in items[:5]],
        }
        out_path.write_text(
            yaml.safe_dump(payload, sort_keys=False, allow_unicode=True),
            encoding="utf-8",
        )
        return out_path
