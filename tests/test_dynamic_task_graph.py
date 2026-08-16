from pruva.planning import classify, compile_graph
from pruva.planning.graph import validate_dependencies


def test_three_scenarios_are_different():
    incident = [t.id for t in compile_graph("db pool exhausted", "incident")]
    github = [t.id for t in compile_graph("verify release v1.4.2", "github_release")]
    finance = [t.id for t in compile_graph("payout 12000", "financial_claim")]
    assert incident != github != finance
    assert "tsk_config" in incident
    assert "tsk_ci" in github
    assert "tsk_compare" in finance
    validate_dependencies(compile_graph("x", "incident"))


def test_classifier():
    assert classify("checkout timeouts") == "incident"
    assert classify("github CI for commit abc") == "github_release"
    assert classify("invoice payout mismatch") == "financial_claim"
