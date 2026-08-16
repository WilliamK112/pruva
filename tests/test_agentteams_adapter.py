from pathlib import Path

from pruva.collaboration import validate_manifest
from pruva.runtime import execute_run


def test_manifest_validates_official_v12_shape():
    report = validate_manifest()
    assert report["ok"], report["errors"]
    assert report["agt_available"] is False or isinstance(report["agt_available"], bool)


def test_agentteams_backend_does_not_fake_apply():
    from pruva.collaboration import apply_status

    run = execute_run("checkout timeouts", collaboration="agentteams")
    assert run.collaboration == "agentteams"
    status = apply_status()
    assert status["ok"] is True
    assert status["applied"] is False
    assert "pending environment" in status["reason"]


def test_deleting_agentteams_name_would_break_adapter():
    source = Path("src/pruva/collaboration/agentteams.py").read_text()
    assert "workerMembers" in source
    assert "agentteams.io/v1beta1" in source
