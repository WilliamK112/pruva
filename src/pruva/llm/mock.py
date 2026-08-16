from __future__ import annotations

from typing import Any

from pruva.llm.base import ModelProvider


class MockProvider(ModelProvider):
    name = "mock"

    def generate_structured(self, prompt: str, schema: dict[str, Any] | None = None) -> dict[str, Any]:
        return {"provider": self.name, "prompt_chars": len(prompt), "schema": bool(schema), "text": ""}

    def judge(self, claim: str, evidence: list[str]) -> dict[str, Any]:
        return {
            "provider": self.name,
            "admissible": False,
            "reason": "LLM judge is level 5 only; deterministic evidence must decide first.",
            "claim": claim[:120],
            "evidence_n": len(evidence),
        }
