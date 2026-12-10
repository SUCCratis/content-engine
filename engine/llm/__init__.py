"""Pluggable tiered LLM and embedding provider factory."""

from __future__ import annotations

from typing import Literal

from engine.config import EngineSettings
from engine.llm.base import LLMProvider, local_hash_embed
from engine.llm.claude_provider import ClaudeProvider
from engine.llm.demo_provider import DemoProvider
from engine.llm.gemini_provider import GeminiProvider


def get_llm_provider(
    settings: EngineSettings,
    role: Literal["fast", "writer", "critic"] = "fast",
) -> LLMProvider:
    """Instantiate the configured LLM provider for a given role ('fast', 'writer', or 'critic')."""
    provider = settings.llm_provider.lower()
    if provider == "gemini" and settings.gemini_api_key:
        if role == "writer":
            return GeminiProvider(
                api_key=settings.gemini_api_key,
                model=settings.llm_writer_model,
                fallback_model=settings.llm_writer_fallback_model,
                role="writer",
            )
        if role == "critic":
            fallback = (
                settings.llm_writer_fallback_model
                if settings.llm_critic_model != settings.llm_writer_fallback_model
                else None
            )
            return GeminiProvider(
                api_key=settings.gemini_api_key,
                model=settings.llm_critic_model,
                fallback_model=fallback,
                role="critic",
            )
        return GeminiProvider(
            api_key=settings.gemini_api_key,
            model=settings.llm_fast_model,
            fallback_model=None,
            role="fast",
        )
    if provider == "claude" and settings.anthropic_api_key:
        return ClaudeProvider(api_key=settings.anthropic_api_key)
    return DemoProvider()


__all__ = [
    "LLMProvider",
    "DemoProvider",
    "GeminiProvider",
    "ClaudeProvider",
    "get_llm_provider",
    "local_hash_embed",
]
