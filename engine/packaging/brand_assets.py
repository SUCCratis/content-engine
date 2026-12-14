"""Deterministic channel brand kit renderer (`engine brand <channel_slug>`).

Reads `channels/<slug>.yaml` dynamically (never hardcodes channel names or initials) and
renders YouTube-ready static brand assets via Remotion:
- `channels/<slug>/brand/avatar.png` (800x800 `ChannelAvatar`)
- `channels/<slug>/brand/banner.png` (2560x1440 `ChannelBanner`, 1546x423 mobile safe zone)
"""

from __future__ import annotations

import json
import re
import tempfile
from dataclasses import dataclass
from pathlib import Path

from engine.config import EngineSettings
from engine.models import ChannelProfile
from engine.packaging.render_bridge import _resolve_npx, _run_remotion
from engine.router import load_channels

_LEADING_ARTICLES = {"the", "a", "an"}
_WORD_RE = re.compile(r"[A-Za-z0-9]+")


@dataclass
class BrandAssetsResult:
    channel_slug: str
    channel_name: str
    monogram: str
    avatar_path: Path
    banner_path: Path


def derive_monogram(name: str, override: str = "") -> str:
    """Return explicit monogram override, or derive clean 1-2 char initials from `name`."""
    explicit = (override or "").strip().upper()
    if explicit:
        return explicit[:3]
    words = _WORD_RE.findall(name or "")
    if not words:
        return "CH"
    significant = [w for w in words if w.lower() not in _LEADING_ARTICLES] or words
    if len(significant) == 1:
        word = significant[0].upper()
        return word[:2] if len(word) >= 2 else word
    return f"{significant[0][0]}{significant[1][0]}".upper()


def _render_still(settings: EngineSettings, comp_id: str, props: dict, out_png: Path) -> Path:
    out_png.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8") as fh:
        json.dump(props, fh)
        props_path = fh.name
    try:
        _run_remotion(
            [
                _resolve_npx(),
                "remotion",
                "still",
                "src/index.ts",
                comp_id,
                str(out_png.resolve()),
                f"--props={props_path}",
                "--overwrite",
            ],
            cwd=settings.renderer_dir,
        )
    finally:
        Path(props_path).unlink(missing_ok=True)
    return out_png


def load_channel_by_slug(channels_dir: Path, slug: str) -> ChannelProfile:
    channels = {c.slug: c for c in load_channels(channels_dir)}
    if slug not in channels:
        available = ", ".join(sorted(channels)) or "(none)"
        raise KeyError(f"Unknown channel slug {slug!r}. Available: {available}")
    return channels[slug]


def render_channel_brand_assets(
    settings: EngineSettings,
    channel_slug: str,
    out_dir: Path | None = None,
    colophon: str = "PRIMARY-SOURCE DATA · VERIFIED SERIES",
    tagline_override: str | None = None,
) -> BrandAssetsResult:
    """Render `avatar.png` and `banner.png` from live `channels/<slug>.yaml` settings."""
    ch = load_channel_by_slug(settings.channels_dir, channel_slug)
    monogram = derive_monogram(ch.name, ch.monogram)
    tagline = (
        tagline_override.strip()
        if tagline_override is not None
        else (ch.bookends.outro_line or ch.tagline or "").strip()
    )
    target_dir = (out_dir or (settings.channels_dir / ch.slug / "brand")).resolve()
    theme = ch.theme.model_dump(mode="json")

    avatar_path = _render_still(
        settings,
        "ChannelAvatar",
        {"theme": theme, "monogram": monogram},
        target_dir / "avatar.png",
    )
    banner_path = _render_still(
        settings,
        "ChannelBanner",
        {
            "theme": theme,
            "channel_name": ch.name,
            "tagline": tagline,
            "colophon": colophon,
        },
        target_dir / "banner.png",
    )
    return BrandAssetsResult(
        channel_slug=ch.slug,
        channel_name=ch.name,
        monogram=monogram,
        avatar_path=avatar_path,
        banner_path=banner_path,
    )
