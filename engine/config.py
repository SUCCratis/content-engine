"""Centralized configuration and directory resolution for the content engine."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path
from dotenv import load_dotenv


@dataclass(frozen=True)
class EngineSettings:
    """Resolved paths and runtime provider settings."""

    root_dir: Path
    channels_dir: Path
    proposed_channels_dir: Path
    output_dir: Path
    renderer_dir: Path
    renderer_public_dir: Path
    db_path: Path
    llm_provider: str
    llm_fast_model: str
    llm_writer_model: str
    llm_writer_fallback_model: str
    gemini_api_key: str
    anthropic_api_key: str
    youtube_api_key: str
    audio_provider: str
    elevenlabs_api_key: str
    local_audio_path: str
    llm_critic_model: str = "gemini-4-hydrogen"
    gemini_tts_model: str = "gemini-3.8-flash-tts"
    # Optional separate key for Gemini TTS; empty means reuse gemini_api_key.
    gemini_tts_api_key: str = ""
    # Word timing for voices without timestamps (Gemini TTS, local files): auto | whisper | off.
    word_aligner: str = "auto"
    whisper_model: str = "base.en"
    whisper_device: str = "cpu"
    # Recording studio: role for on-demand delivery coaching (audio-capable Gemini model).
    llm_coach_model: str = "gemini-3.5-flash-lite"
    # Speech-to-speech for AUDIO_PROVIDER=recorded: elevenlabs | none (your own voice). Required there.
    s2s_provider: str = ""
    # Empty means the channel YAML's audio.elevenlabs_voice_id (a stock/designed voice you have rights to).
    elevenlabs_s2s_voice_id: str = ""
    elevenlabs_s2s_model: str = "eleven_multilingual_sts_v2"
    elevenlabs_s2s_remove_noise: bool = False
    # Post-render AI frame review: off | ollama:<model> | gemini[:<model>] (see engine/qa/frame_review.py).
    qa_review: str = "off"
    # Thumbnail art model (Gemini image generation; paid per image).
    image_model: str = "gemini-nano-banana-3"
    # `engine watch` viewer review model (empty = the writer model).
    watch_model: str = ""
    ollama_host: str = "http://127.0.0.1:11434"
    fps: int = 30

    @classmethod
    def load(cls, root_dir: Path | None = None) -> "EngineSettings":
        """Load settings from `.env` and resolve canonical project directories."""
        resolved_root = (
            Path(root_dir).resolve()
            if root_dir is not None
            else Path(__file__).resolve().parent.parent
        )
        load_dotenv(resolved_root / ".env", override=False)

        channels_dir = resolved_root / "channels"
        proposed_dir = channels_dir / "_proposed"
        output_dir = resolved_root / "output"
        renderer_dir = resolved_root / "renderer"
        renderer_public_dir = renderer_dir / "public"
        db_path = output_dir / "engine.db"

        output_dir.mkdir(parents=True, exist_ok=True)
        channels_dir.mkdir(parents=True, exist_ok=True)
        proposed_dir.mkdir(parents=True, exist_ok=True)

        return cls(
            root_dir=resolved_root,
            channels_dir=channels_dir,
            proposed_channels_dir=proposed_dir,
            output_dir=output_dir,
            renderer_dir=renderer_dir,
            renderer_public_dir=renderer_public_dir,
            db_path=db_path,
            llm_provider=os.getenv("LLM_PROVIDER", "demo").strip().lower(),
            llm_fast_model=os.getenv("LLM_FAST_MODEL", "gemini-3.5-flash-lite").strip(),
            llm_writer_model=os.getenv("LLM_WRITER_MODEL", "gemini-4-neon").strip(),
            llm_writer_fallback_model=os.getenv(
                "LLM_WRITER_FALLBACK_MODEL", "gemini-4-hydrogen"
            ).strip(),
            llm_critic_model=os.getenv(
                "LLM_CRITIC_MODEL", "gemini-4-hydrogen"
            ).strip(),
            gemini_api_key=os.getenv("GEMINI_API_KEY", "").strip(),
            anthropic_api_key=os.getenv("ANTHROPIC_API_KEY", "").strip(),
            youtube_api_key=os.getenv("YOUTUBE_API_KEY", "").strip(),
            audio_provider=os.getenv("AUDIO_PROVIDER", "edge_tts").strip().lower(),
            elevenlabs_api_key=os.getenv("ELEVENLABS_API_KEY", "").strip(),
            local_audio_path=os.getenv("LOCAL_AUDIO_PATH", "").strip(),
            gemini_tts_model=os.getenv(
                "GEMINI_TTS_MODEL", "gemini-3.8-flash-tts"
            ).strip(),
            gemini_tts_api_key=os.getenv("GEMINI_TTS_API_KEY", "").strip(),
            word_aligner=os.getenv("WORD_ALIGNER", "auto").strip().lower(),
            whisper_model=os.getenv("WHISPER_MODEL", "base.en").strip(),
            whisper_device=os.getenv("WHISPER_DEVICE", "cpu").strip().lower(),
            # Coaching defaults to the fast tier; override with LLM_COACH_MODEL.
            llm_coach_model=(
                os.getenv("LLM_COACH_MODEL", "").strip()
                or os.getenv("LLM_FAST_MODEL", "gemini-3.5-flash-lite").strip()
            ),
            s2s_provider=os.getenv("S2S_PROVIDER", "").strip().lower(),
            elevenlabs_s2s_voice_id=os.getenv("ELEVENLABS_S2S_VOICE_ID", "").strip(),
            qa_review=os.getenv("QA_REVIEW", "off").strip(),
            image_model=os.getenv("IMAGE_MODEL", "gemini-nano-banana-3").strip(),
            watch_model=os.getenv("WATCH_MODEL", "").strip(),
            ollama_host=os.getenv("OLLAMA_HOST_URL", "http://127.0.0.1:11434").strip(),
            elevenlabs_s2s_model=os.getenv(
                "ELEVENLABS_S2S_MODEL", "eleven_multilingual_sts_v2"
            ).strip(),
            elevenlabs_s2s_remove_noise=os.getenv("ELEVENLABS_S2S_REMOVE_NOISE", "")
            .strip()
            .lower()
            in {"1", "true", "yes", "on"},
        )
