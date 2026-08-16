from pruva.models import ClaimStatus
from pruva.runtime import execute_run


def test_conflict_is_an_object_not_a_coin_flip():
    run = execute_run("checkout timeouts")
    assert run.conflicts
    assert run.conflicts[0].status == "resolved"
    statuses = {c.claim_type: c.status for c in run.claims}
    assert statuses["config_change"] is ClaimStatus.SETTLED
    assert statuses["no_change_assertion"] is ClaimStatus.REJECTED
    assert run.conflicts[0].reason
