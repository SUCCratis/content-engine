"""Deterministic offline DemoProvider so tests and demos work at $0 API cost."""

from __future__ import annotations

from typing import TypeVar

from pydantic import BaseModel

from engine.llm.base import LLMProvider, local_hash_embed

T = TypeVar("T", bound=BaseModel)


class DemoProvider(LLMProvider):
    """Offline deterministic provider used when LLM_PROVIDER=demo or no API key is set."""

    name = "demo"
    last_model_used = "demo"

    def complete_json(
        self,
        system_prompt: str,
        user_prompt: str,
        schema: type[T],
    ) -> T:
        raise NotImplementedError(
            "DemoProvider relies on deterministic pipeline compilers in research/narrative."
        )

    def complete_text(self, system_prompt: str, user_prompt: str) -> str:
        return ""

    def search_grounded(self, prompt: str) -> tuple[str, list[dict[str, str]]]:
        return "", []

    def embed(self, texts: list[str]) -> list[list[float]]:
        return local_hash_embed(texts)
