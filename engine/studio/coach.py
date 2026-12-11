"""On-demand delivery coaching (key N in the recorder): a paid Gemini audio call.

Sends one take plus its script line to `LLM_COACH_MODEL` (defaults to the fast tier)
and returns at most two short delivery notes. Never about accent.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from engine.config import EngineSettings
from engine.llm.gemini_provider import build_gemini_config

COACH_SYSTEM = (
    "You are a voice director for documentary narration. You hear one recorded take and its "
    "script line. Give at most two short notes (under 12 words each) on DELIVERY only: pace, "
    "emphasis, pausing, energy, pitch movement, clarity of key words, sentence endings. "
    "Never comment on accent or how 'native' the speaker sounds: a voice converter handles that. "
    "If the take is good, say so in one note. Output one note per line, no bullets, no preamble."
)


class CoachConfigError(RuntimeError):
    pass


def coach_take(
    settings: EngineSettings, wav_path: Path, script_text: str, client: Any | None = None
) -> list[str]:
    if client is None:
        if not settings.gemini_api_key:
            raise CoachConfigError("Coaching needs GEMINI_API_KEY in .env.")
        from google import genai

        client = genai.Client(api_key=settings.gemini_api_key)
    from google.genai import types

    model = settings.llm_coach_model
    resp = client.models.generate_content(
        model=model,
        contents=[
            types.Part.from_bytes(data=Path(wav_path).read_bytes(), mime_type="audio/wav"),
            f'Script line: "{script_text}"',
        ],
        config=build_gemini_config(model_name=model, system_prompt=COACH_SYSTEM),
    )
    text = (getattr(resp, "text", "") or "").strip()
    notes = [ln.strip(" -•*\t") for ln in text.splitlines() if ln.strip(" -•*\t")]
    return notes[:2] or ["(no notes returned)"]
