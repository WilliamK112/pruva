from pruva.models import Claim, ClaimStatus, Evidence, EvidenceGrade, Risk, Run
from pruva.verification import evaluate_claim, schema_ok


def test_schema_rule():
    claim = Claim(author="investigator", statement="", evidence_ids=[], confidence=0.5)
    ok, _ = schema_ok(claim)
    assert ok is False


def test_stale_ticket_conflicts_with_config():
    run = Run(objective="x")
    config = Evidence(
        source="mock_config",
        kind="api",
        pointer="p",
        digest="d",
        summary="c",
        collected_by="investigator",
        authority_grade=EvidenceGrade.A,
        raw={"current": 8},
    )
    ticket = Evidence(
        source="mock_ticket",
        kind="api",
        pointer="p",
        digest="e",
        summary="t",
        collected_by="investigator",
        raw={"note": "no change"},
    )
    run.evidence.extend([config, ticket])
    change = Claim(
        author="investigator",
        statement="pool changed",
        claim_type="config_change",
        evidence_ids=[config.evidence_id, ticket.evidence_id],
        confidence=0.7,
    )
    stale = Claim(
        author="investigator",
        statement="no configuration change",
        claim_type="no_change_assertion",
        evidence_ids=[ticket.evidence_id],
        confidence=0.4,
        risk=Risk.R0,
    )
    run.claims.extend([change, stale])
    result = evaluate_claim(run, stale)
    assert result["conflict"] is True
    assert result["status"] is ClaimStatus.REJECTED
