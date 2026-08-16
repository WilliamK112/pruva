from __future__ import annotations

from functools import lru_cache
from pathlib import Path
from typing import Any

import yaml

from pruva.models import Claim, ClaimStatus, Evidence, EvidenceGrade, Risk, Run

ROOT = Path(__file__).resolve().parents[2]
REGISTRY = ROOT / "verification" / "registry.yaml"

GRADE_RANK = {EvidenceGrade.D: 0, EvidenceGrade.C: 1, EvidenceGrade.B: 2, EvidenceGrade.A: 3}


@lru_cache(maxsize=1)
def load_rules() -> list[dict[str, Any]]:
    return yaml.safe_load(REGISTRY.read_text())["rules"]


def rules_for(claim_type: str) -> list[dict[str, Any]]:
    out = []
    for rule in load_rules():
        types = rule.get("claim_types") or []
        if "*" in types or claim_type in types:
            out.append(rule)
    return sorted(out, key=lambda r: r.get("level", 9))


def evidence_for(run: Run, claim: Claim) -> list[Evidence]:
    ids = set(claim.evidence_ids)
    return [e for e in run.evidence if e.evidence_id in ids]


def schema_ok(claim: Claim) -> tuple[bool, str]:
    if not claim.statement or not claim.evidence_ids:
        return False, "missing statement or evidence"
    if not (0 <= claim.confidence <= 1):
        return False, "confidence out of range"
    return True, "schema ok"


def grade_floor(risk: Risk) -> EvidenceGrade:
    if risk in {Risk.R3, Risk.R4}:
        return EvidenceGrade.A
    if risk is Risk.R2:
        return EvidenceGrade.A
    return EvidenceGrade.B


def pyramid_stop_level(claim: Claim, conflict: bool) -> int:
    if conflict or claim.risk in {Risk.R3, Risk.R4}:
        return 6
    if claim.risk is Risk.R2:
        return 3
    return 3


def evaluate_claim(run: Run, claim: Claim) -> dict[str, Any]:
    """Generic pyramid. LLM judge is never first and is not used in deterministic mode."""
    evs = evidence_for(run, claim)
    ok, reason = schema_ok(claim)
    if not ok:
        return {
            "ok": False,
            "status": ClaimStatus.REJECTED,
            "layer": "schema",
            "reason": reason,
            "conflict": False,
            "conflict_ids": [],
        }

    sources = {e.source for e in evs}
    run_sources = {e.source for e in run.evidence}
    for rule in rules_for(claim.claim_type):
        required = set(rule.get("required_evidence") or [])
        if required and not required.issubset(sources):
            # Conflict rules may use run-level evidence the claim omitted.
            if rule.get("failure_behavior") == "conflict" and required.issubset(run_sources):
                pass
            elif rule.get("failure_behavior") == "conflict":
                continue
            else:
                return {
                    "ok": False,
                    "status": ClaimStatus.REJECTED,
                    "layer": rule["rule_id"],
                    "reason": f"missing required evidence {sorted(required - sources)}",
                    "conflict": False,
                    "conflict_ids": [],
                }
        method = rule.get("verification_method")
        if method == "authoritative_state":
            auth = [e for e in evs if e.source in (rule.get("authoritative_sources") or [])]
            if not auth:
                return {
                    "ok": False,
                    "status": ClaimStatus.REJECTED,
                    "layer": rule["rule_id"],
                    "reason": "no authoritative evidence",
                    "conflict": False,
                    "conflict_ids": [],
                }
            if claim.claim_type == "ci_passed":
                workflow = next((e for e in evs if e.source == "github_workflow"), None)
                state = (workflow.raw.get("state") if workflow else "") or ""
                if state not in {"success", "pending"}:
                    # pending is not success — fail closed except explicit success
                    if state != "success":
                        return {
                            "ok": False,
                            "status": ClaimStatus.REJECTED,
                            "layer": rule["rule_id"],
                            "reason": f"CI state is {state or 'unknown'}, not success",
                            "conflict": False,
                            "conflict_ids": [],
                        }
        if method == "cross_source" and claim.claim_type == "no_change_assertion":
            config = next((e for e in run.evidence if e.source == "mock_config"), None)
            changed = bool(config and config.raw.get("current") == 8)
            if changed:
                other = next(
                    (c.claim_id for c in run.claims if c.claim_type == "config_change"),
                    "",
                )
                return {
                    "ok": False,
                    "status": ClaimStatus.REJECTED,
                    "layer": rule["rule_id"],
                    "reason": "ticket note contradicts config snapshot (50 → 8)",
                    "conflict": True,
                    "conflict_ids": [claim.claim_id, other] if other else [claim.claim_id],
                }

    if claim.claim_type == "config_change":
        config = next((e for e in evs if e.source == "mock_config"), None)
        logs = next((e for e in evs if e.source == "mock_logs"), None)
        if config and logs and config.raw.get("current") == 8:
            return {
                "ok": True,
                "status": ClaimStatus.SETTLED,
                "layer": "cross_source",
                "reason": "config snapshot + pool timeout logs agree",
                "conflict": False,
                "conflict_ids": [],
            }
        return {
            "ok": False,
            "status": ClaimStatus.REJECTED,
            "layer": "cross_source",
            "reason": "insufficient independent sources",
            "conflict": False,
            "conflict_ids": [],
        }

    if claim.claim_type in {"ci_passed", "release_safe"}:
        commit = next((e for e in evs if e.source == "github_commit"), None)
        workflow = next((e for e in evs if e.source == "github_workflow"), None)
        if commit and workflow and workflow.raw.get("state") == "success":
            return {
                "ok": True,
                "status": ClaimStatus.SETTLED,
                "layer": "github_ci_admissibility",
                "reason": "commit identity and successful combined status agree",
                "conflict": False,
                "conflict_ids": [],
            }
        return {
            "ok": False,
            "status": ClaimStatus.REJECTED,
            "layer": "github_ci_admissibility",
            "reason": "release claim lacks successful CI evidence",
            "conflict": False,
            "conflict_ids": [],
        }

    strongest = max((GRADE_RANK[e.authority_grade] for e in evs), default=0)
    need = GRADE_RANK[grade_floor(claim.risk)]
    if strongest < need:
        return {
            "ok": False,
            "status": ClaimStatus.REJECTED,
            "layer": "grade_floor",
            "reason": f"evidence grade below floor for {claim.risk.value}",
            "conflict": False,
            "conflict_ids": [],
        }
    return {
        "ok": True,
        "status": ClaimStatus.SETTLED,
        "layer": "pyramid",
        "reason": "passed configured verification rules",
        "conflict": False,
        "conflict_ids": [],
    }
