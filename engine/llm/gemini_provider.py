"""Google Gemini LLM provider with model tiering, ThinkingConfig, 503 fallback, and Search Grounding."""

from __future__ import annotations

import json
import logging
import time
from typing import Any, Literal, TypeVar

from pydantic import BaseModel

from engine.llm.base import LLMProvider, local_hash_embed

T = TypeVar("T", bound=BaseModel)
logger = logging.getLogger(__name__)


def build_gemini_config(
    model_name: str,
    system_prompt: str = "",
    response_schema: type[BaseModel] | None = None,
    use_google_search: bool = False,
) -> Any:
    """Build GenerateContentConfig respecting gemini-4-neon ThinkingConfig rules.

    For gemini-4-* thinking models:
    - Uses thinking_config=ThinkingConfig(thinking_level="medium")
    - Does NOT pass legacy thinking_budget
    - Does NOT pass temperature, top_p, or top_k overrides
    """
    from google.genai import types

    kwargs: dict[str, Any] = {}
    if system_prompt:
        kwargs["system_instruction"] = system_prompt

    is_thinking_v4 = "gemini-4" in model_name.lower()
    if is_thinking_v4:
        kwargs["thinking_config"] = types.ThinkingConfig(thinking_level="medium")
    elif not use_google_search:
        kwargs["temperature"] = 0.3

    if response_schema is not None:
        kwargs["response_mime_type"] = "application/json"
        kwargs["response_schema"] = response_schema

    if use_google_search:
        kwargs["tools"] = [types.Tool(google_search=types.GoogleSearch())]

    return types.GenerateContentConfig(**kwargs)


class GeminiProvider(LLMProvider):
    """Gemini provider supporting fast & writer roles, 503 fallback, and Google Search grounding."""

    name = "gemini"

    def __init__(
        self,
        api_key: str,
        model: str = "gemini-3.5-flash-lite",
        fallback_model: str | None = None,
        role: Literal["fast", "writer", "critic"] = "fast",
        embed_model: str = "text-embedding-004",
        client: Any | None = None,
    ) -> None:
        if client is not None:
            self._client = client
        else:
            from google import genai

            self._client = genai.Client(api_key=api_key)
        self._model = model
        self._fallback_model = fallback_model
        self._role = role
        self._embed_model = embed_model
        self.last_model_used = model

    def _candidate_models(self) -> list[str]:
        candidates = [self._model]
        if self._fallback_model and self._fallback_model != self._model:
            candidates.append(self._fallback_model)
        return candidates

    def _call_with_fallback(
        self,
        contents: str,
        system_prompt: str = "",
        response_schema: type[BaseModel] | None = None,
        use_google_search: bool = False,
        max_retries_per_model: int = 3,
    ) -> Any:
        candidates = self._candidate_models()
        last_err: Exception | None = None

        for m_idx, model_name in enumerate(candidates):
            cfg = build_gemini_config(
                model_name=model_name,
                system_prompt=system_prompt,
                response_schema=response_schema,
                use_google_search=use_google_search,
            )
            for attempt in range(max_retries_per_model):
                try:
                    resp = self._client.models.generate_content(
                        model=model_name,
                        contents=contents,
                        config=cfg,
                    )
                    self.last_model_used = model_name
                    if m_idx > 0:
                        logger.warning(
                            "Gemini %s fell back to %s after transient error.",
                            self._model,
                            model_name,
                        )
                    return resp
                except Exception as exc:
                    last_err = exc
                    msg = str(exc)
                    is_transient = "503" in msg or "UNAVAILABLE" in msg or "429" in msg
                    if is_transient:
                        if attempt < max_retries_per_model - 1:
                            time.sleep(min(4.0, 1.5 * (attempt + 1)))
                            continue
                        # Exhausted retries on this model -> break to next fallback candidate
                        break
                    raise
        assert last_err is not None
        raise last_err

    def complete_json(
        self,
        system_prompt: str,
        user_prompt: str,
        schema: type[T],
    ) -> T:
        response = self._call_with_fallback(
            contents=user_prompt,
            system_prompt=system_prompt,
            response_schema=schema,
        )
        raw = response.text or "{}"
        return schema.model_validate(json.loads(raw))

    def complete_text(
        self,
        system_prompt: str,
        user_prompt: str,
    ) -> str:
        response = self._call_with_fallback(
            contents=user_prompt,
            system_prompt=system_prompt,
            response_schema=None,
        )
        return (response.text or "").strip()

    def search_grounded(
        self,
        prompt: str,
    ) -> tuple[str, list[dict[str, str]]]:
        response = self._call_with_fallback(
            contents=prompt,
            system_prompt=(
                "You are an investigative financial reporter. Use Google Search to find "
                "concrete, verifiable facts, named companies, specific studies, dates, and URLs."
            ),
            response_schema=None,
            use_google_search=True,
        )
        text = (response.text or "").strip()
        chunks: list[dict[str, str]] = []
        seen_urls: set[str] = set()

        candidates = getattr(response, "candidates", None) or []
        if candidates:
            gm = getattr(candidates[0], "grounding_metadata", None)
            raw_chunks = getattr(gm, "grounding_chunks", None) or []
            for ch in raw_chunks:
                web = getattr(ch, "web", None)
                if web:
                    uri = str(getattr(web, "uri", "") or "").strip()
                    title = str(getattr(web, "title", "") or "").strip()
                    if uri and uri not in seen_urls:
                        seen_urls.add(uri)
                        chunks.append({"title": title or uri, "url": uri})
        return text, chunks

    def embed(self, texts: list[str]) -> list[list[float]]:
        try:
            resp = self._client.models.embed_content(
                model=self._embed_model,
                contents=texts,
            )
            if getattr(resp, "embeddings", None):
                return [list(e.values) for e in resp.embeddings]
        except Exception:
            pass
        return local_hash_embed(texts)
