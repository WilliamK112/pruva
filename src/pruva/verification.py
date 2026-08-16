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
    if risk in {Risk.R2, Risk.R3, Risk.R4}:
        return EvidenceGrade.A
    return EvidenceGrade.B


def pyramid_stop_level(claim: Claim, conflict: bool) -> int:
    if conflict or claim.risk in {Risk.R3, Risk.R4}:
        return 6
    return 3


def _lookup(raw: dict[str, Any], path: str) -> Any:
    cur: Any = raw
    for part in path.split("."):
        if not isinstance(cur, dict):
            return None
        cur = cur.get(part)
    return cur


def _source(evs: list[Evidence], name: str) -> Evidence | None:
    return next((e for e in evs if e.source == name), None)


def _reject(layer: str, reason: str, conflict: bool = False, ids: list[str] | None = None) -> dict[str, Any]:
    return {
        "ok": False,
        "status": ClaimStatus.REJECTED,
        "layer": layer,
        "reason": reason,
        "conflict": conflict,
        "conflict_ids": ids or [],
    }


def _settle(layer: str, reason: str) -> dict[str, Any]:
    return {
        "ok": True,
        "status": ClaimStatus.SETTLED,
        "layer": layer,
        "reason": reason,
        "conflict": False,
        "conflict_ids": [],
    }


def evaluate_claim(run: Run, claim: Claim) -> dict[str, Any]:
    """Rule registry + evidence predicates. LLM judge is never first."""
    evs = evidence_for(run, claim)
    ok, reason = schema_ok(claim)
    if not ok:
        return _reject("schema", reason)

    sources = {e.source for e in evs}
    run_sources = {e.source for e in run.evidence}
    last_ok: dict[str, Any] | None = None

    for rule in rules_for(claim.claim_type):
        method = rule.get("verification_method")
        if method == "schema":
            continue
        required = set(rule.get("required_evidence") or [])
        if required and not required.issubset(sources):
            if rule.get("failure_behavior") == "conflict" and required.issubset(run_sources):
                pass
            elif rule.get("failure_behavior") == "conflict":
                continue
            else:
                return _reject(
                    rule["rule_id"],
                    f"missing required evidence {sorted(required - sources)}",
                )

        if method == "authoritative_state":
            auth = [e for e in evs if e.source in (rule.get("authoritative_sources") or [])]
            if not auth:
                return _reject(rule["rule_id"], "no authoritative evidence")
            last_ok = _settle(rule["rule_id"], "authoritative evidence present")

        if method in {"field_equals", "authoritative_state"} and rule.get("source"):
            item = _source(evs, rule["source"])
            actual = _lookup(item.raw if item else {}, rule.get("json_path") or "")
            expected = rule.get("equals")
            if actual != expected:
                return _reject(
                    rule["rule_id"],
                    f"{rule.get('source')}.{rule.get('json_path')} is {actual!r}, expected {expected!r}",
                )
            last_ok = _settle(rule["rule_id"], f"{rule['source']}.{rule.get('json_path')} matches")

        if method in {"cross_source", "contradict_run_field"}:
            src = rule.get("source") or (rule.get("authoritative_sources") or [None])[0]
            item = next((e for e in run.evidence if e.source == src), None)
            actual = _lookup(item.raw if item else {}, rule.get("json_path") or "current")
            expected = rule.get("equals")
            if expected is not None and actual == expected:
                other = next(
                    (
                        c.claim_id
                        for c in run.claims
                        if c.claim_type == rule.get("opposing_claim_type")
                    ),
                    "",
                )
                return _reject(
                    rule["rule_id"],
                    rule.get("description") or "contradicting independent evidence",
                    conflict=True,
                    ids=[claim.claim_id, other] if other else [claim.claim_id],
                )

    strongest = max((GRADE_RANK[e.authority_grade] for e in evs), default=0)
    need = GRADE_RANK[grade_floor(claim.risk)]
    if strongest < need:
        return _reject("grade_floor", f"evidence grade below floor for {claim.risk.value}")
    if last_ok:
        return last_ok
    return _settle("pyramid", "passed configured verification rules")
