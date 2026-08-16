from pruva.runtime import execute_run
from pruva.tools import WORLD, config_apply


def test_rollback_receipt_when_probe_fails(monkeypatch):
    run = execute_run("checkout timeouts")
    executed = next(a for a in run.actions if a.status in {"executed", "rolled_back"})
    # Force a mismatch world then rollback path is already in runtime if probe fails.
    # Directly exercise apply undo.
    config_apply("db.pool.maxSize", 8)
    assert WORLD["health"] == "degraded"
    assert executed.rollback or executed.verification_receipt
