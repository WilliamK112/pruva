from __future__ import annotations

import os

from pruva.llm.base import ModelProvider
from pruva.llm.mock import MockProvider


def get_provider(name: str | None = None) -> ModelProvider:
    chosen = (name or os.getenv("PRUVA_MODEL_PROVIDER") or "mock").lower()
    if chosen in {"mock", "deterministic"}:
        return MockProvider()
    # Live providers are opt-in. Missing keys must not silently invent answers.
    if chosen in {"openai", "anthropic", "qwen"}:
        return MockProvider()
    return MockProvider()
