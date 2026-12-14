"""Unit tests for deterministic `engine package` publish-package compiler."""

from __future__ import annotations

import json
import struct
from pathlib import Path

import pytest

from engine.cli import build_parser, main
from engine.config import EngineSettings
from engine.packaging.brand_assets import derive_monogram, render_channel_brand_assets
from engine.packaging.publish_package import (
    build_publish_package,
    extract_attributions,
    format_timestamp,
    render_publish_package_markdown,
    write_publish_package,
)


def _fake_png(width: int, height: int) -> bytes:
    """Minimal valid PNG signature + IHDR chunk for dimension parsing."""
    ihdr = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)
    return b"\x89PNG\r\n\x1a\n" + struct.pack(">I", len(ihdr)) + b"IHDR" + ihdr + b"\x00\x00\x00\x00"


def _seed_episode(tmp_path: Path) -> Path:
    ep = tmp_path / "grid-power-brief"
    (ep / "assets").mkdir(parents=True)

    (ep / "01_dossier.json").write_text(
        json.dumps(
            {
                "topic": "Why Residential Power Bills Outpaced Wholesale Electricity",
                "hook_thesis": "Retail power prices rose 34.2% since 2020 even as wholesale natural gas cooled.",
                "series": [
                    {
                        "id": "s_elec",
                        "title": "Electricity CPI",
                        "series_id": "CUSR0000SEHF01",
                        "provider": "FRED",
                        "source_name": "Federal Reserve Economic Data (FRED)",
                        "source_url": "https://fred.stlouisfed.org/series/CUSR0000SEHF01",
                        "dataset_or_date": "FRED CUSR0000SEHF01 (2020-01 to 2026-06)",
                    }
                ],
                "cited_sources": [
                    {
                        "id": "src_eia",
                        "title": "Electric Power Monthly Table 5.6",
                        "publisher": "U.S. Energy Information Administration",
                        "url": "https://www.eia.gov/electricity/monthly/",
                        "date": "2026",
                    },
                    # Duplicate trailing-slash URL should deduplicate cleanly
                    {
                        "id": "src_eia_dup",
                        "title": "Electric Power Monthly",
                        "publisher": "EIA",
                        "url": "https://www.eia.gov/electricity/monthly",
                        "date": "2026",
                    },
                ],
                "facts": [
                    {
                        "id": "f_ferc",
                        "source_name": "FERC",
                        "source_url": "https://www.ferc.gov/industries-data/electric",
                        "dataset_or_date": "2025 Rate Filings",
                    }
                ],
            }
        ),
        encoding="utf-8",
    )

    (ep / "03_script.md").write_text(
        "\n".join(
            [
                "# Why Your Electric Bill Won't Drop",
                "",
                "## Beat: b01_bill | shot=media_or_3d_hero | act=hook",
                "Chapter: Chapter 1 — The Meter Contradiction",
                "",
                "## Beat: b02_grid | shot=data_chart | act=act1",
                "Chapter: Chapter 1 — The Meter Contradiction",
                "",
                "## Beat: b03_ratebase | shot=data_chart | act=act2",
                "Chapter: Chapter 2 — How Utilities Earn Guaranteed Returns",
                "",
                "## Beat: b04_floor | shot=media_or_3d_hero | act=payoff",
                "Chapter: Chapter 3 — The Permanent Rate Floor",
            ]
        ),
        encoding="utf-8",
    )

    (ep / "main_props.json").write_text(
        json.dumps(
            {
                "title": "Why Your Electric Bill Won't Drop",
                "topic": "Residential Electricity Costs",
                "fps": 30,
                "total_frames": 3600,
                "outro_start_frame": 3420,
                "outro_frames": 180,
                "channel_profile": {
                    "slug": "macro_signal",
                    "name": "Macro Signal",
                    "bookends": {"outro_line": "Every figure on screen names its source."},
                },
                "beats": [
                    {"id": "b01_bill", "start_frame": 0, "duration_frames": 900, "source_url": "https://fred.stlouisfed.org/series/CUSR0000SEHF01"},
                    {"id": "b02_grid", "start_frame": 900, "duration_frames": 900},
                    {"id": "b03_ratebase", "start_frame": 1800, "duration_frames": 900},
                    {"id": "b04_floor", "start_frame": 2700, "duration_frames": 720},
                ],
            }
        ),
        encoding="utf-8",
    )

    (ep / "assets" / "NOTES.md").write_text(
        "\n".join(
            [
                "# Asset notes",
                "",
                "## Required credit (paste into the video description)",
                'This work is based on "Utility Meter" (https://example.org/meter) by creatorX licensed under CC-BY-4.0 (https://creativecommons.org/licenses/by/4.0/)',
                "",
                "Used in `b01_bill.mp4`.",
                "",
                "## CC0 sources (no credit required)",
                "- Paper003 texture (CC0)",
            ]
        ),
        encoding="utf-8",
    )

    (ep / "assets" / "thumbnail_slot_a.png").write_bytes(_fake_png(1280, 720))
    (ep / "06_qa_report.md").write_text("# QA\n\n**PASS** · 0 fail · 1 warn · 4 beats\n", encoding="utf-8")
    return ep


def test_format_timestamp() -> None:
    assert format_timestamp(0) == "00:00"
    assert format_timestamp(57.9) == "00:58"
    assert format_timestamp(522.73) == "08:43"
    assert format_timestamp(3661) == "1:01:01"


def test_build_and_render_publish_package(tmp_path: Path) -> None:
    ep = _seed_episode(tmp_path)
    pkg, out_path = write_publish_package(ep)

    assert out_path == ep / "09_publish_package.md"
    assert out_path.exists()
    assert pkg.timestamps_verified is True
    assert [(c.timestamp, c.title) for c in pkg.chapters] == [
        ("00:00", "The Meter Contradiction"),
        ("01:00", "How Utilities Earn Guaranteed Returns"),
        ("01:30", "The Permanent Rate Floor"),
    ]
    # Deduplicated URLs (EIA with and without trailing slash merged into 1)
    assert len(pkg.sources) == 3
    assert any("CUSR0000SEHF01" in s.url for s in pkg.sources)
    assert any("eia.gov" in s.url for s in pkg.sources)
    assert any("ferc.gov" in s.url for s in pkg.sources)

    # CC-BY credit extracted, internal "Used in ..." and CC0 section excluded
    assert len(pkg.attributions) == 1
    assert "Utility Meter" in pkg.attributions[0]
    assert "CC-BY-4.0" in pkg.attributions[0]

    # Thumbnail scanned with dimensions
    assert len(pkg.thumbnails) == 1
    assert pkg.thumbnails[0].rel_path == "assets/thumbnail_slot_a.png"
    assert (pkg.thumbnails[0].width, pkg.thumbnails[0].height) == (1280, 720)

    md = out_path.read_text(encoding="utf-8")
    assert "00:00 The Meter Contradiction" in md
    assert "01:00 How Utilities Earn Guaranteed Returns" in md
    assert "01:30 The Permanent Rate Floor" in md
    assert "Credits\n" in md
    assert "Sources & data\n" in md
    assert "—" not in md.split("```text", 1)[1].split("```", 1)[0]
    assert "PASS · 0 fail · 1 warn · 4 beats" in md
    assert "`01:54–02:00`" in md


def test_extract_attributions_ignores_cc0_and_missing(tmp_path: Path) -> None:
    ep = tmp_path / "empty"
    ep.mkdir()
    assert extract_attributions(ep) == []


def test_cli_package_command_runs(tmp_path: Path) -> None:
    ep = _seed_episode(tmp_path)
    parser = build_parser()
    args = parser.parse_args(["package", str(ep)])
    assert args.command == "package"
    rc = main(["package", str(ep)])
    assert rc == 0
    assert (ep / "09_publish_package.md").exists()


def test_fallback_to_storyboard_when_unrendered(tmp_path: Path) -> None:
    ep = tmp_path / "unrendered"
    ep.mkdir()
    (ep / "04_storyboard.json").write_text(
        json.dumps(
            {
                "title": "Unrendered Draft",
                "topic": "Draft Topic",
                "fps": 30,
                "channel_profile": {"slug": "macro_signal", "name": "Macro Signal"},
                "beats": [
                    {"id": "b1", "chapter_label": "01 / Opening", "target_seconds": 10.0},
                    {"id": "b2", "chapter_label": "02 / Evidence", "target_seconds": 12.0},
                ],
            }
        ),
        encoding="utf-8",
    )
    pkg = build_publish_package(ep)
    assert pkg.timestamps_verified is False
    assert [(c.timestamp, c.title) for c in pkg.chapters] == [("00:00", "Opening"), ("00:10", "Evidence")]
    md = render_publish_package_markdown(pkg)
    assert "estimated from `04_storyboard.json`" in md


def test_missing_props_and_storyboard_raises(tmp_path: Path) -> None:
    ep = tmp_path / "broken"
    ep.mkdir()
    with pytest.raises(FileNotFoundError):
        build_publish_package(ep)


def test_derive_monogram() -> None:
    assert derive_monogram("Ledger Line") == "LL"
    assert derive_monogram("The Basis Point") == "BP"
    assert derive_monogram("The Basis Point", override="tbp") == "TBP"
    assert derive_monogram("Forensic") == "FO"


def test_publish_package_prefers_live_channel_yaml_name(tmp_path: Path) -> None:
    ep = _seed_episode(tmp_path)
    channels_dir = tmp_path / "channels"
    channels_dir.mkdir()
    (channels_dir / "macro_signal.yaml").write_text(
        "\n".join(
            [
                "slug: macro_signal",
                "name: Ledger Line",
                "monogram: LL",
                "tagline: Primary-source economics.",
                "editorial_lens: Forensic macro.",
                "tone: Analytical",
                "target_audience: US adults",
                "routing:",
                "  min_rpm: 12.0",
                "bookends:",
                "  outro_line: Every number names its filing.",
            ]
        ),
        encoding="utf-8",
    )
    # main_props.json still has stale "Macro Signal", but live YAML overrides it cleanly
    pkg = build_publish_package(ep, channels_dir=channels_dir)
    assert pkg.channel_name == "Ledger Line"
    assert pkg.outro_line == "Every number names its filing."
    md = render_publish_package_markdown(pkg)
    assert "Ledger Line. Not financial, legal, or investment advice." in md
    assert "Macro Signal" not in md


def test_brand_assets_reads_live_yaml_and_monogram(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    channels_dir = tmp_path / "channels"
    channels_dir.mkdir()
    (channels_dir / "macro_signal.yaml").write_text(
        "\n".join(
            [
                "slug: macro_signal",
                "name: The Basis Point",
                "monogram: BP",
                "tagline: Follow the ledger.",
                "editorial_lens: Forensic macro.",
                "tone: Analytical",
                "target_audience: US adults",
                "routing:",
                "  min_rpm: 12.0",
                "bookends:",
                "  outro_line: Every figure on screen names its source.",
            ]
        ),
        encoding="utf-8",
    )
    captured: list[tuple[str, dict]] = []

    def _fake_remotion(cmd: list[str], cwd: Path) -> None:
        comp_id = cmd[4]
        props_arg = next(a for a in cmd if a.startswith("--props="))
        props = json.loads(Path(props_arg.split("=", 1)[1]).read_text(encoding="utf-8"))
        captured.append((comp_id, props))
        Path(cmd[5]).write_bytes(_fake_png(16, 16))

    monkeypatch.setattr("engine.packaging.brand_assets._run_remotion", _fake_remotion)
    monkeypatch.setattr("engine.packaging.brand_assets._resolve_npx", lambda: "npx")

    import dataclasses

    settings = dataclasses.replace(EngineSettings.load(), root_dir=tmp_path, channels_dir=channels_dir)
    res = render_channel_brand_assets(settings, "macro_signal")

    assert res.channel_name == "The Basis Point"
    assert res.monogram == "BP"
    assert res.avatar_path.exists()
    assert res.banner_path.exists()
    assert captured[0][0] == "ChannelAvatar"
    assert captured[0][1]["monogram"] == "BP"
    assert captured[1][0] == "ChannelBanner"
    assert captured[1][1]["channel_name"] == "The Basis Point"
    assert captured[1][1]["tagline"] == "Every figure on screen names its source."

    parser = build_parser()
    args = parser.parse_args(["brand", "macro_signal"])
    assert args.command == "brand"
    assert args.channel_slug == "macro_signal"
