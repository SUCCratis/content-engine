"""AI thumbnail options: an image model draws the art (no text), the renderer typesets the words.

For each writer thumbnail concept (`storyboard.thumbnail_concepts`), up to `count`:
1. the overlay text must pass the dossier number check (no $ or % that isn't in 01_dossier.json);
2. `IMAGE_MODEL` (default `gemini-nano-banana-3`) draws the focal visual on the channel's paper,
   with the text side left empty and no lettering at all;
3. if a reviewer is configured (`QA_REVIEW`), it checks the art for stray text or numbers;
4. Remotion composition `ThumbnailArt` lays the exact words over it in the channel's fonts.

Outputs `assets/thumbnail_a.png`, `_b`, `_c` (1280x720). The producer picks one and saves it
as `assets/thumbnail.png`. Image models invent figures when asked to draw text, so they never do.
"""

from __future__ import annotations

import base64
import json
import re
import shutil
import string
import tempfile
from dataclasses import dataclass
from pathlib import Path

import httpx
from pydantic import BaseModel

from engine.config import EngineSettings
from engine.models import ChannelProfile, FactGraph, Storyboard, ThumbnailConcept
from engine.narrative.asset_briefs import find_ungrounded_thumbnail_numbers
from engine.packaging.render_bridge import _resolve_npx, _run_remotion

# Brand/publication references are stripped from art prompts (no imitation of real outlets).
_STYLE_REFS = re.compile(r"\b(?:FT|Economist|NYT|WSJ|Bloomberg|Reuters|Vox|Guardian)[- ]?(?:style|like)?\b", re.I)
_QUOTED = re.compile(r"[\"'‘’“”][^\"'‘’“”]{1,60}[\"'‘’“”]")
_FIGURES = re.compile(r"(?<![\w#])[+\-]?\$?\d[\d,.]*\s?%?")


@dataclass
class ThumbnailOption:
    label: str
    concept: str
    text: str
    path: Path | None
    art_path: Path | None
    notes: list[str]


class ArtText(BaseModel):
    has_text: bool = False
    text_seen: str = ""


def clean_visual(description: str) -> str:
    """Strip quoted text, figures, outlet style references and lettering words from a visual description."""
    visual = re.sub(r"\s*\(?#[0-9A-Fa-f]{6}\)?", "", description.replace("`", ""))  # palette comes from the theme
    visual = _QUOTED.sub("", visual)
    visual = _FIGURES.sub("", _STYLE_REFS.sub("", visual))
    visual = re.sub(r"\b(?:legible|reading|displaying|labeled|labelled|figures?|text|headline|caption)\b", "", visual, flags=re.I)
    return re.sub(r"\s{2,}", " ", visual).strip(" ,.;")


NO_TEXT = ("ABSOLUTELY NO text, letters, numbers, labels, logos, mastheads or signage anywhere in the image; "
           "any document or screen shows only illegible lines. No real people, no real brands.")


def art_prompt(concept: ThumbnailConcept, channel: ChannelProfile, text_side: str = "left") -> str:
    """Focal visual -> image prompt with no lettering and an empty side for the overlay."""
    visual = clean_visual(concept.focal_visual)
    t = channel.theme
    other = "right" if text_side == "left" else "left"
    return (
        f"YouTube thumbnail art, 16:9. {visual}. "
        f"Print-editorial look on warm paper {t.bg} with subtle grain, ink {t.ink}, one accent {t.danger}. "
        f"Place the single focal subject in the {other} 60% of the frame; keep the {text_side} 40% as clean, "
        "empty paper for words added later. Bold, simple, high contrast, readable at phone size. " + NO_TEXT
    )


def _generate_art(client, model: str, prompt: str, out_base: Path, size: str = "1K") -> Path:
    from google.genai import types

    resp = client.models.generate_content(
        model=model,
        contents=prompt,
        config=types.GenerateContentConfig(
            response_modalities=["IMAGE"],
            image_config=types.ImageConfig(aspect_ratio="16:9", image_size=size),
        ),
    )
    for part in resp.candidates[0].content.parts:
        data = getattr(part, "inline_data", None)
        if data and data.data:
            ext = ".png" if "png" in (data.mime_type or "") else ".jpg"
            path = out_base.with_suffix(ext)
            path.write_bytes(data.data)
            return path
    raise RuntimeError(f"{model} returned no image")


def check_art_text(settings: EngineSettings, art: Path) -> ArtText | None:
    """Ask the configured reviewer whether the art contains any lettering. None when no reviewer."""
    from engine.qa.frame_review import parse_reviewer

    kind, model = parse_reviewer(settings.qa_review)
    prompt = ("Does this image contain any readable letters, words or digits (ignore illegible scribble lines)? "
              "has_text true/false; text_seen = what you can read, else empty.")
    if kind == "ollama":
        resp = httpx.post(f"{settings.ollama_host.rstrip('/')}/api/chat", timeout=600, json={
            "model": model, "stream": False, "think": False, "format": ArtText.model_json_schema(),
            "options": {"temperature": 0},
            "messages": [{"role": "user", "content": prompt, "images": [base64.b64encode(art.read_bytes()).decode()]}],
        })
        resp.raise_for_status()
        return ArtText.model_validate_json(resp.json()["message"]["content"])
    if kind == "gemini":
        from google import genai
        from google.genai import types

        from engine.llm.gemini_provider import build_gemini_config

        client = genai.Client(api_key=settings.gemini_api_key)
        model = model or settings.llm_fast_model
        mime = "image/png" if art.suffix == ".png" else "image/jpeg"
        r = client.models.generate_content(
            model=model, contents=[types.Part.from_bytes(data=art.read_bytes(), mime_type=mime), prompt],
            config=build_gemini_config(model_name=model, response_schema=ArtText))
        return ArtText.model_validate_json(r.text)
    return None


def compose_thumbnail(settings: EngineSettings, slug: str, art: Path, text: str, channel: ChannelProfile,
                      out_png: Path, tone: str = "danger", text_side: str = "left", badge: str = "",
                      subtext: str = "", font_family: str = "sans", show_border: bool = True) -> Path:
    """Render the ThumbnailArt composition (art + exact words) to a 1280x720 PNG."""
    stage_dir = settings.renderer_public_dir / "episode_assets" / slug / "_thumb_art"
    stage_dir.mkdir(parents=True, exist_ok=True)
    shutil.copy2(art, stage_dir / art.name)
    props = {"theme": channel.theme.model_dump(mode="json"), "art_src": f"episode_assets/{slug}/_thumb_art/{art.name}",
             "text": text, "tone": tone, "text_side": text_side, "badge": badge, "subtext": subtext,
             "font_family": font_family, "show_border": show_border}
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8") as fh:
        json.dump(props, fh)
        props_path = fh.name
    try:
        _run_remotion([_resolve_npx(), "remotion", "still", "src/index.ts", "ThumbnailArt", str(out_png.resolve()),
                       f"--props={props_path}", "--overwrite"], cwd=settings.renderer_dir)
    finally:
        Path(props_path).unlink(missing_ok=True)
    return out_png


def make_thumbnail_options(settings: EngineSettings, ep_dir: Path, count: int = 3, log=None) -> list[ThumbnailOption]:
    """Generate up to `count` thumbnail options from the storyboard's thumbnail concepts (paid image calls)."""
    sb = Storyboard.model_validate_json((ep_dir / "04_storyboard.json").read_text(encoding="utf-8"))
    facts = FactGraph.model_validate_json((ep_dir / "01_dossier.json").read_text(encoding="utf-8"))
    concepts = sb.thumbnail_concepts[:count]
    if not concepts:
        raise ValueError("No thumbnail_concepts in 04_storyboard.json; run the storyboard stage first.")
    if not settings.gemini_api_key:
        raise RuntimeError("Thumbnails need GEMINI_API_KEY in .env.")
    from google import genai

    client = genai.Client(api_key=settings.gemini_api_key)
    assets = ep_dir / "assets"
    art_dir = assets / "_thumb_art"
    art_dir.mkdir(parents=True, exist_ok=True)
    slug = ep_dir.name
    options: list[ThumbnailOption] = []
    for label, concept in zip(string.ascii_lowercase, concepts):
        notes: list[str] = []
        text = concept.text_overlay.strip()
        bad = find_ungrounded_thumbnail_numbers(text, facts)
        if bad:
            options.append(ThumbnailOption(label, concept.concept_name, text, None, None,
                                           [f"skipped: {bad} not in 01_dossier.json"]))
            continue
        if log:
            log(f"thumbnail {label}: drawing '{concept.concept_name}'")
        art = _generate_art(client, settings.image_model, art_prompt(concept, sb.channel_profile), art_dir / f"thumb_{label}")
        seen = check_art_text(settings, art)
        if seen is None:
            notes.append("art not checked for stray text (QA_REVIEW is off)")
        elif seen.has_text:
            notes.append(f"art contains text: {seen.text_seen!r} — check before using")
        out = compose_thumbnail(settings, slug, art, text, sb.channel_profile, assets / f"thumbnail_{label}.png",
                                tone=sb.thumbnail_spec.semantic_tone)
        options.append(ThumbnailOption(label, concept.concept_name, text, out, art, notes))
    return options
