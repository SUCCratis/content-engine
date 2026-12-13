"""Image-model art for illustration beats (`MediaOr3DHero`) that are hard to draw in code.

Only illustration beats qualify. Clippings must stay real screenshots of a cited source, and
data beats are drawn by the renderer from dossier numbers, so neither is ever generated here.

`engine art episodes/<slug> --beats b11,b58` writes candidates to `assets/_art/<beat_id>.png`.
With `--apply`, each candidate replaces `assets/<beat_id>.*` and the old file moves to
`assets/_replaced/`. The prompt is the beat's visual direction plus its narration, with all
lettering banned: labels belong in the renderer, where the words are exact.
"""

from __future__ import annotations

import shutil
from dataclasses import dataclass
from pathlib import Path

from engine.config import EngineSettings
from engine.models import ChannelProfile, Storyboard, VisualComponentType
from engine.packaging.thumbnail import NO_TEXT, _generate_art, check_art_text, clean_visual

ART_COMPONENTS = {VisualComponentType.MEDIA_OR_3D_HERO}
_IMAGE_EXTS = (".png", ".jpg", ".jpeg", ".webp")


@dataclass
class BeatArt:
    beat_id: str
    path: Path | None
    notes: list[str]


def beat_art_prompt(visual_direction: str, narration: str, channel: ChannelProfile) -> str:
    t = channel.theme
    style = channel.visual_grammar.illustration_style.strip() or (
        f"Hand-inked print-editorial style on warm paper {t.bg} with subtle grain, ink {t.ink}, "
        f"sparing accents {t.warning} and {t.danger}."
    )
    return (
        f"Editorial illustration, 16:9, for a video line that says: \"{narration.strip()}\" "
        f"Scene: {clean_visual(visual_direction)}. "
        f"{style} One clear focal subject, accurate and "
        "well-proportioned, generous empty paper around it, keep the bottom fifth clear for a caption. "
        + NO_TEXT
    )


def make_beat_art(settings: EngineSettings, ep_dir: Path, beat_ids: list[str] | None = None, apply: bool = False,
                  size: str = "1K", log=None) -> list[BeatArt]:
    """Generate art for the named illustration beats (default: all of them). Paid image calls."""
    sb = Storyboard.model_validate_json((ep_dir / "04_storyboard.json").read_text(encoding="utf-8"))
    wanted = [b.strip().lower() for b in beat_ids or [] if b.strip()]
    beats = [b for b in sb.beats if b.visual_component in ART_COMPONENTS]
    if wanted:
        picked = [b for b in sb.beats if any(b.id.lower() == w or b.id.lower().startswith(w + "_") for w in wanted)]
        bad = [b.id for b in picked if b.visual_component not in ART_COMPONENTS]
        if bad:
            raise ValueError(f"Not illustration beats (only MediaOr3DHero can be generated): {bad}")
        beats = picked
    if not beats:
        raise ValueError("No matching illustration beats.")
    if not settings.gemini_api_key:
        raise RuntimeError("Beat art needs GEMINI_API_KEY in .env.")
    from google import genai

    client = genai.Client(api_key=settings.gemini_api_key)
    assets = ep_dir / "assets"
    out_dir = assets / "_art"
    out_dir.mkdir(parents=True, exist_ok=True)
    results: list[BeatArt] = []
    for b in beats:
        if log:
            log(f"art {b.id}: drawing")
        prompt = beat_art_prompt(b.visual_direction or b.headline, b.narration, sb.channel_profile)
        art = _generate_art(client, settings.image_model, prompt, out_dir / b.id, size=size)
        notes: list[str] = []
        seen = check_art_text(settings, art)
        if seen is None:
            notes.append("not checked for stray text (QA_REVIEW is off)")
        elif seen.has_text:
            notes.append(f"contains text: {seen.text_seen!r}; not applied" if apply else f"contains text: {seen.text_seen!r}")
        if apply and not (seen and seen.has_text):
            replaced = assets / "_replaced"
            for old in assets.glob(f"{b.id}.*"):
                if old.suffix.lower() in _IMAGE_EXTS + (".mp4", ".mov", ".webm"):
                    replaced.mkdir(exist_ok=True)
                    shutil.move(str(old), replaced / old.name)
                    notes.append(f"old {old.name} moved to assets/_replaced/")
            final = assets / f"{b.id}{art.suffix}"
            shutil.copy2(art, final)
            art = final
        results.append(BeatArt(b.id, art, notes))
    return results
