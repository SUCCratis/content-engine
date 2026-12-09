"""Anthropic Claude LLM provider using the official anthropic SDK."""

from __future__ import annotations

import json
import os
import re
from typing import TypeVar

from pydantic import BaseModel

from engine.llm.base import LLMProvider, local_hash_embed

T = TypeVar("T", bound=BaseModel)


class ClaudeProvider(LLMProvider):
    """Claude provider backed by an Anthropic API key."""

    name = "claude"

    def __init__(self, api_key: str, model: str | None = None) -> None:
        import anthropic

        self._client = anthropic.Anthropic(api_key=api_key)
        self._model = model or os.getenv("CLAUDE_MODEL", "claude-sonnet-4-5")
        self.last_model_used = self._model

    def complete_json(
        self,
        system_prompt: str,
        user_prompt: str,
        schema: type[T],
    ) -> T:
        schema_json = json.dumps(schema.model_json_schema(), indent=2)
        prompt = (
            f"{user_prompt}\n\n"
            f"Respond ONLY with valid JSON matching this JSON Schema:\n{schema_json}"
        )
        message = self._client.messages.create(
            model=self._model,
            max_tokens=4096,
            system=system_prompt,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.3,
        )
        self.last_model_used = self._model
        text = "".join(
            block.text for block in message.content if getattr(block, "type", "") == "text"
        )
        match = re.search(r"\{[\s\S]*\}", text)
        payload = match.group(0) if match else text
        return schema.model_validate(json.loads(payload))

    def complete_text(self, system_prompt: str, user_prompt: str) -> str:
        message = self._client.messages.create(
            model=self._model,
            max_tokens=4096,
            system=system_prompt,
            messages=[{"role": "user", "content": user_prompt}],
            temperature=0.4,
        )
        self.last_model_used = self._model
        return "".join(
            block.text for block in message.content if getattr(block, "type", "") == "text"
        ).strip()

    def embed(self, texts: list[str]) -> list[list[float]]:
        return local_hash_embed(texts)
