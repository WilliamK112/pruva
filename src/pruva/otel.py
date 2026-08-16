from __future__ import annotations

import os
from typing import Any

from opentelemetry import trace
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import ConsoleSpanExporter, SimpleSpanProcessor

_provider: TracerProvider | None = None


def setup_tracer(service_name: str = "pruva") -> trace.Tracer:
    global _provider
    if _provider is None:
        resource = Resource.create({"service.name": service_name, "service.version": "0.1.0"})
        _provider = TracerProvider(resource=resource)
        if os.getenv("PRUVA_OTEL_CONSOLE"):
            _provider.add_span_processor(SimpleSpanProcessor(ConsoleSpanExporter()))
        trace.set_tracer_provider(_provider)
    return trace.get_tracer("pruva.settlement")


def genai_attrs(
    *,
    run_id: str,
    agent_id: str = "",
    skill_id: str = "",
    tool_name: str = "",
    task_id: str = "",
) -> dict[str, Any]:
    """Subset of OpenTelemetry GenAI semantic conventions plus settlement fields."""
    attrs: dict[str, Any] = {
        "gen_ai.system": "pruva",
        "pruva.run_id": run_id,
    }
    if agent_id:
        attrs["pruva.agent_id"] = agent_id
        attrs["gen_ai.agent.name"] = agent_id
    if skill_id:
        attrs["pruva.skill_id"] = skill_id
        attrs["gen_ai.operation.name"] = "invoke_skill"
    if tool_name:
        attrs["gen_ai.tool.name"] = tool_name
    if task_id:
        attrs["pruva.task_id"] = task_id
    return attrs
