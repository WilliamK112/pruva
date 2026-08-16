from pruva.identity import AGENT_TOOLS, CredentialDenied, allow_tool
from pruva.runtime import execute_run


def test_verifier_cannot_apply_config():
    try:
        allow_tool("verifier", "mock_config.apply")
        raise AssertionError("verifier must not hold write credentials")
    except CredentialDenied:
        pass


def test_investigator_cannot_apply_config():
    try:
        allow_tool("investigator", "mock_config.apply")
        raise AssertionError("investigator must not hold write credentials")
    except CredentialDenied:
        pass


def test_executor_cannot_read_ticket():
    try:
        allow_tool("executor", "mock_ticket")
        raise AssertionError("executor must not hold ticket credentials")
    except CredentialDenied:
        pass


def test_roles_are_not_the_same_credential_set():
    assert AGENT_TOOLS["investigator"] != AGENT_TOOLS["executor"]
    assert AGENT_TOOLS["verifier"] != AGENT_TOOLS["executor"]
    assert "mock_config.apply" not in AGENT_TOOLS["investigator"]
    run = execute_run("checkout timeouts")
    assert set(run.agents) >= {"coordinator", "investigator", "verifier", "executor"}
