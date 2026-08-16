from pruva.otel import recorded_spans
from pruva.runtime import execute_run


def test_sdk_records_skill_and_tool_spans():
    run = execute_run("checkout timeouts")
    spans = recorded_spans()
    names = [span.name for span in spans]
    assert any(name.startswith("pruva.skill.") for name in names)
    assert any(name.startswith("pruva.tool.") for name in names)
    assert any(span.attributes.get("pruva.run_id") == run.run_id for span in spans)
    assert any(span.attributes.get("gen_ai.system") == "pruva" for span in spans)
    assert len(spans) >= len(run.traces)
