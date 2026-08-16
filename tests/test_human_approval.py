from pruva.runtime import decide_approval, execute_run


def test_approve_and_reject():
    run = execute_run("checkout timeouts")
    blocked = next(a for a in run.actions if a.status == "awaiting_approval")
    decide_approval(run, blocked.action_id, "human.l2", "approved")
    assert blocked.status == "approved"
    run2 = execute_run("checkout timeouts")
    blocked2 = next(a for a in run2.actions if a.status == "awaiting_approval")
    decide_approval(run2, blocked2.action_id, "human.l2", "rejected")
    assert blocked2.status == "rejected"


def test_expire_and_multipart_r4():
    run = execute_run("checkout timeouts")
    blocked = next(a for a in run.actions if a.status == "awaiting_approval")
    decide_approval(run, blocked.action_id, "system", "expired")
    assert blocked.status == "expired"
    run2 = execute_run("checkout timeouts")
    blocked2 = next(a for a in run2.actions if a.status == "awaiting_approval")
    blocked2.required_approvers = 2
    decide_approval(run2, blocked2.action_id, "human.l2", "approved")
    assert blocked2.status == "awaiting_approval"
    decide_approval(run2, blocked2.action_id, "human.l3", "approved")
    assert blocked2.status == "approved"
