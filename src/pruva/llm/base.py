from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any


class ModelProvider(ABC):
    """Optional LLM plane. Settlement stays deterministic-first."""

    name: str = "base"

    @abstractmethod
    def generate_structured(self, prompt: str, schema: dict[str, Any] | None = None) -> dict[str, Any]:
        ...

    @abstractmethod
    def judge(self, claim: str, evidence: list[str]) -> dict[str, Any]:
        ...
