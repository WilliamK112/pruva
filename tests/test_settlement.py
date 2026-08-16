from pruva.models import ClaimStatus, Risk, RunStatus
from pruva.policy import gate
from pruva.registry import PermissionDenied, invoke, load_registry
from pruva.runtime import AGENTS, execute_run
from pruva.tools import reset_tool_state, traces_get
from pruva.tools import ToolError


def test_registry_loads_core_skills():
    specs = load_registry()
    assert "issue_verdict" in specs
    assert "collect_evidence" in specs
    assert specs["execute_action"].required_permissions is Risk.R2


def test_permission_denies_verifier_execute():
    try:
        invoke(
            "execute_action",
            "verifier",
            AGENTS["verifier"],
            {"action_id": "x"},
            lambda payload: {"status": "nope"},
        )
        raise AssertionError("should deny")
    except PermissionDenied:
        pass


def test_policy_r3_needs_human():
    decision = gate(Risk.R3)
    assert decision["needs_human"] is True
    assert decision["allowed"] is False


def test_trace_timeout_then_success():
    reset_tool_state()
    try:
        traces_get("unit")
        raise AssertionError("first call should timeout")
    except ToolError as exc:
        assert exc.error_type == "timeout"
    assert traces_get("unit")["ok"] is True


def test_full_settlement_loop():
    run = execute_run("checkout timeouts")
    assert len(run.agents) >= 3
    assert {c.status for c in run.claims} == {ClaimStatus.SETTLED, ClaimStatus.REJECTED}
    assert run.conflicts
    assert run.conflicts[0].status == "resolved"
    assert run.replan_count == 1
    assert any(a.status == "executed" and a.risk is Risk.R2 for a in run.actions)
    assert any(a.status == "awaiting_approval" and a.risk is Risk.R3 for a in run.actions)
    assert run.status is RunStatus.AWAITING_APPROVAL
    assert any(s.error_type == "timeout" for s in run.traces)
    assert run.lessons[0].epistemic.value == "inference"
    assert all(m.claims == m.claims for m in run.messages)
    assert any(t.id == "tsk_verify" for t in run.task_graph)
