from pruva.runtime import execute_run
from pruva.tools import WORLD


def test_post_execution_probe_matches_expected():
    run = execute_run("checkout timeouts")
    executed = next(a for a in run.actions if a.status == "executed")
    assert executed.execution_receipt
    assert executed.verification_receipt.get("ok") is True
    assert WORLD["db.pool.maxSize"] == 50
    assert WORLD["health"] == "ok"
