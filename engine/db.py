"""SQLite persistence for opportunities, emergent trend clusters, runs, and analytics."""

from __future__ import annotations

import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from engine.models import Opportunity


class EngineDB:
    """Lightweight SQLite store backing the Radar, Router, and Incubator."""

    def __init__(self, db_path: Path) -> None:
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_schema()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_schema(self) -> None:
        with self._connect() as conn:
            conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS opportunities (
                    id TEXT PRIMARY KEY,
                    source TEXT NOT NULL,
                    title TEXT NOT NULL,
                    angle TEXT NOT NULL,
                    summary TEXT NOT NULL,
                    url TEXT NOT NULL,
                    velocity_score REAL NOT NULL,
                    outlier_ratio REAL NOT NULL,
                    estimated_rpm REAL NOT NULL,
                    data_verifiability REAL NOT NULL,
                    saturation_score REAL NOT NULL,
                    composite_score REAL NOT NULL,
                    tags_json TEXT NOT NULL,
                    collected_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS incubator_items (
                    opportunity_id TEXT PRIMARY KEY,
                    title TEXT NOT NULL,
                    angle TEXT NOT NULL,
                    estimated_rpm REAL NOT NULL,
                    composite_score REAL NOT NULL,
                    tags_json TEXT NOT NULL,
                    embedding_json TEXT NOT NULL,
                    cluster_id TEXT,
                    created_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS incubator_clusters (
                    cluster_id TEXT PRIMARY KEY,
                    label TEXT NOT NULL,
                    proposed_slug TEXT,
                    item_count INTEGER NOT NULL,
                    avg_rpm REAL NOT NULL,
                    status TEXT NOT NULL,
                    proposed_yaml_path TEXT,
                    updated_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS runs (
                    run_id TEXT PRIMARY KEY,
                    channel_slug TEXT NOT NULL,
                    topic TEXT NOT NULL,
                    title TEXT NOT NULL,
                    output_dir TEXT NOT NULL,
                    status TEXT NOT NULL,
                    created_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS analytics_feedback (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    run_id TEXT NOT NULL,
                    channel_slug TEXT NOT NULL,
                    ctr REAL,
                    avg_view_pct REAL,
                    rpm REAL,
                    recorded_at TEXT NOT NULL
                );
                """
            )

    def upsert_opportunities(self, items: list[Opportunity]) -> None:
        """Persist or update scored opportunities."""
        with self._connect() as conn:
            for item in items:
                conn.execute(
                    """
                    INSERT INTO opportunities (
                        id, source, title, angle, summary, url,
                        velocity_score, outlier_ratio, estimated_rpm,
                        data_verifiability, saturation_score, composite_score,
                        tags_json, collected_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    ON CONFLICT(id) DO UPDATE SET
                        velocity_score=excluded.velocity_score,
                        outlier_ratio=excluded.outlier_ratio,
                        estimated_rpm=excluded.estimated_rpm,
                        composite_score=excluded.composite_score,
                        collected_at=excluded.collected_at
                    """,
                    (
                        item.id,
                        item.source,
                        item.title,
                        item.angle,
                        item.summary,
                        item.url,
                        item.velocity_score,
                        item.outlier_ratio,
                        item.estimated_rpm,
                        item.data_verifiability,
                        item.saturation_score,
                        item.composite_score,
                        json.dumps(item.tags),
                        item.collected_at,
                    ),
                )

    def list_opportunities(self, limit: int = 50) -> list[Opportunity]:
        """Return opportunities sorted by composite score descending."""
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM opportunities ORDER BY composite_score DESC LIMIT ?",
                (limit,),
            ).fetchall()
        return [
            Opportunity(
                id=r["id"],
                source=r["source"],
                title=r["title"],
                angle=r["angle"],
                summary=r["summary"],
                url=r["url"],
                velocity_score=r["velocity_score"],
                outlier_ratio=r["outlier_ratio"],
                estimated_rpm=r["estimated_rpm"],
                data_verifiability=r["data_verifiability"],
                saturation_score=r["saturation_score"],
                composite_score=r["composite_score"],
                tags=json.loads(r["tags_json"]),
                collected_at=r["collected_at"],
            )
            for r in rows
        ]

    def upsert_incubator_item(
        self,
        opp: Opportunity,
        embedding: list[float],
        cluster_id: str | None = None,
    ) -> None:
        """Store an unmatched high-RPM opportunity in the Emergent Trend Incubator."""
        now = datetime.now(timezone.utc).isoformat()
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO incubator_items (
                    opportunity_id, title, angle, estimated_rpm, composite_score,
                    tags_json, embedding_json, cluster_id, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(opportunity_id) DO UPDATE SET
                    estimated_rpm=excluded.estimated_rpm,
                    composite_score=excluded.composite_score,
                    embedding_json=excluded.embedding_json,
                    cluster_id=COALESCE(excluded.cluster_id, incubator_items.cluster_id)
                """,
                (
                    opp.id,
                    opp.title,
                    opp.angle,
                    opp.estimated_rpm,
                    opp.composite_score,
                    json.dumps(opp.tags),
                    json.dumps(embedding),
                    cluster_id,
                    now,
                ),
            )

    def list_incubator_items(self) -> list[dict[str, Any]]:
        """Fetch all incubated items with parsed embeddings and tags."""
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM incubator_items ORDER BY composite_score DESC"
            ).fetchall()
        return [
            {
                "opportunity_id": r["opportunity_id"],
                "title": r["title"],
                "angle": r["angle"],
                "estimated_rpm": r["estimated_rpm"],
                "composite_score": r["composite_score"],
                "tags": json.loads(r["tags_json"]),
                "embedding": json.loads(r["embedding_json"]),
                "cluster_id": r["cluster_id"],
                "created_at": r["created_at"],
            }
            for r in rows
        ]

    def update_incubator_cluster_assignments(
        self, assignments: dict[str, str]
    ) -> None:
        """Persist cluster_id per opportunity_id."""
        with self._connect() as conn:
            for opp_id, cid in assignments.items():
                conn.execute(
                    "UPDATE incubator_items SET cluster_id = ? WHERE opportunity_id = ?",
                    (cid, opp_id),
                )

    def upsert_cluster(
        self,
        cluster_id: str,
        label: str,
        item_count: int,
        avg_rpm: float,
        status: str,
        proposed_slug: str | None = None,
        proposed_yaml_path: str | None = None,
    ) -> None:
        """Create or update an emergent incubator cluster record."""
        now = datetime.now(timezone.utc).isoformat()
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO incubator_clusters (
                    cluster_id, label, proposed_slug, item_count, avg_rpm,
                    status, proposed_yaml_path, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(cluster_id) DO UPDATE SET
                    label=excluded.label,
                    proposed_slug=excluded.proposed_slug,
                    item_count=excluded.item_count,
                    avg_rpm=excluded.avg_rpm,
                    status=excluded.status,
                    proposed_yaml_path=excluded.proposed_yaml_path,
                    updated_at=excluded.updated_at
                """,
                (
                    cluster_id,
                    label,
                    proposed_slug,
                    item_count,
                    avg_rpm,
                    status,
                    proposed_yaml_path,
                    now,
                ),
            )

    def record_run(
        self,
        run_id: str,
        channel_slug: str,
        topic: str,
        title: str,
        output_dir: str,
        status: str,
    ) -> None:
        """Log a production run."""
        now = datetime.now(timezone.utc).isoformat()
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO runs (run_id, channel_slug, topic, title, output_dir, status, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(run_id) DO UPDATE SET status=excluded.status
                """,
                (run_id, channel_slug, topic, title, output_dir, status, now),
            )
