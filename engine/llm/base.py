"""Base LLMProvider interface and deterministic local semantic embedder."""

from __future__ import annotations

import hashlib
import math
import re
from abc import ABC, abstractmethod
from typing import TypeVar

from pydantic import BaseModel

T = TypeVar("T", bound=BaseModel)

_STOPWORDS = {
    "the",
    "and",
    "for",
    "with",
    "that",
    "this",
    "from",
    "into",
    "about",
    "why",
    "how",
    "what",
    "are",
    "was",
    "were",
    "will",
    "have",
    "has",
    "behind",
    "real",
    "new",
    "data",
}


def local_hash_embed(texts: list[str], dims: int = 256) -> list[list[float]]:
    """Compute normalized semantic feature vectors using hashed word & char n-grams."""
    vectors: list[list[float]] = []
    for text in texts:
        vec = [0.0] * dims
        cleaned = re.sub(r"[^a-z0-9\s]", " ", text.lower())
        tokens = [t for t in cleaned.split() if len(t) >= 2 and t not in _STOPWORDS]

        features: list[tuple[str, float]] = [(f"w:{t}", 2.2) for t in tokens]
        for i in range(len(tokens) - 1):
            features.append((f"b:{tokens[i]}_{tokens[i+1]}", 1.8))

        for tok in tokens:
            if len(tok) >= 4:
                for i in range(len(tok) - 3):
                    features.append((f"c:{tok[i:i+4]}", 0.55))

        for feat, weight in features:
            digest = hashlib.blake2b(feat.encode("utf-8"), digest_size=8).digest()
            idx = int.from_bytes(digest[:4], "little") % dims
            sign = 1.0 if (digest[4] & 1) == 0 else -1.0
            vec[idx] += sign * weight

        norm = math.sqrt(sum(v * v for v in vec)) or 1.0
        vectors.append([v / norm for v in vec])
    return vectors


def cosine_similarity(a: list[float], b: list[float]) -> float:
    """Compute cosine similarity between two equal-length vectors."""
    if not a or not b or len(a) != len(b):
        return 0.0
    dot = sum(x * y for x, y in zip(a, b))
    na = math.sqrt(sum(x * x for x in a))
    nb = math.sqrt(sum(y * y for y in b))
    if na == 0.0 or nb == 0.0:
        return 0.0
    return dot / (na * nb)


class LLMProvider(ABC):
    """Abstract interface implemented by Gemini, Claude, and Demo providers."""

    name: str = "base"
    last_model_used: str = "base"

    @abstractmethod
    def complete_json(
        self,
        system_prompt: str,
        user_prompt: str,
        schema: type[T],
    ) -> T:
        """Generate structured JSON validated against a Pydantic model."""

    def complete_text(
        self,
        system_prompt: str,
        user_prompt: str,
    ) -> str:
        """Generate clean Markdown/text output (used for spoken-first 03_script.md)."""
        raise NotImplementedError(f"{self.name} does not implement complete_text.")

    def search_grounded(
        self,
        prompt: str,
    ) -> tuple[str, list[dict[str, str]]]:
        """Run web-grounded research returning (grounded_text, [{'title': ..., 'url': ...}])."""
        return "", []

    def embed(self, texts: list[str]) -> list[list[float]]:
        """Embed texts for semantic routing and clustering."""
        return local_hash_embed(texts)
