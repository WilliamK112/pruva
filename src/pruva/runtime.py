from __future__ import annotations

import time
from typing import Any, Callable

from pruva.models import (
    ActionProposal,
    AgentMessage,
    Claim,
    ClaimStatus,
    Conflict,
    Epistemic,
    Evidence,
    Lesson,
    Risk,
    Run,
    RunStatus,
    Span,
    Task,
    Verdict,
    utcnow,
)
from pruva.policy import gate
from pruva.registry import PermissionDenied, invoke
from pruva.tools import ToolError, reset_tool_state, TOOLS

AGENTS = {
    "coordinator": Risk.R0,
    "investigator": Risk.R0,
    "executor": Risk.R2,
    "verifier": Risk.R0,
}


def _span(run: Run, agent: str, skill: str, **kwargs: Any) -> Span:
    span = Span(run_id=run.run_id, agent_id=agent, skill_id=skill, **kwargs)
    run.traces.append(span)
    return span


def _call_skill(
    run: Run,
    name: str,
    agent: str,
    payload: dict[str, Any],
    fn: Callable[[dict[str, Any]], dict[str, Any]],
    task_id: str = "",
) -> dict[str, Any]:
    started = time.perf_counter()
    try:
        result = invoke(name, agent, AGENTS[agent], payload, fn)
        _span(
            run,
            agent,
            name,
            task_id=task_id,
            input=payload,
            output={k: result[k] for k in result if k != "raw"},
            latency_ms=int((time.perf_counter() - started) * 1000),
            status="ok",
        )
        return result
    except Exception as exc:
        _span(
            run,
            agent,
            name,
            task_id=task_id,
            input=payload,
            latency_ms=int((time.perf_counter() - started) * 1000),
            status="error",
            error_type=type(exc).__name__,
            error_message=str(exc),
        )
        raise


def _collect_one(run: Run, source: str) -> Evidence | None:
    tool = TOOLS[source]
    retries = 0
    while True:
        started = time.perf_counter()
        try:
            result = tool() if source != "mock_traces" else tool(run.run_id)
            evidence = Evidence(
                source=source,
                kind="api_result",
                pointer=f"tool://{source}/{result['digest']}",
                digest=result["digest"],
                summary=str(result["data"])[:240],
                collected_by="investigator",
                raw=result["data"],
            )
            run.evidence.append(evidence)
            _span(
                run,
                "investigator",
                "collect_evidence",
                tool_name=source,
                output={"evidence_id": evidence.evidence_id},
                latency_ms=int((time.perf_counter() - started) * 1000),
                retry_count=retries,
                evidence=[evidence.evidence_id],
            )
            return evidence
        except ToolError as exc:
            retries += 1
            _span(
                run,
                "investigator",
                "collect_evidence",
                tool_name=source,
                latency_ms=int((time.perf_counter() - started) * 1000),
                status="error",
                retry_count=retries,
                error_type=exc.error_type,
                error_message=str(exc),
            )
            if retries > 1 or not exc.retryable:
                return None


def compile_graph(objective: str) -> list[Task]:
    return [
        Task(
            id="tsk_intake",
            goal="Normalize incident input",
            owner="coordinator",
            required_skills=["compile_task_graph"],
            status="done",
        ),
        Task(
            id="tsk_investigate",
            goal="Collect evidence and file claims",
            owner="investigator",
            dependencies=["tsk_intake"],
            required_skills=["collect_evidence", "bind_claim"],
            required_evidence=["config", "logs", "monitoring"],
        ),
        Task(
            id="tsk_verify",
            goal="Settle or reject claims",
            owner="verifier",
            dependencies=["tsk_investigate"],
            required_skills=["validate_schema", "cross_source_verify", "issue_verdict"],
        ),
        Task(
            id="tsk_remediate",
            goal="Propose and execute allowed actions",
            owner="executor",
            dependencies=["tsk_verify"],
            required_skills=["draft_remediation", "create_rollback_plan", "check_policy"],
            risk=Risk.R2,
        ),
        Task(
            id="tsk_review",
            goal="Capture experience",
            owner="coordinator",
            dependencies=["tsk_remediate"],
            required_skills=["capture_experience"],
        ),
    ]


def execute_run(objective: str, scenario: str = "db_pool_exhausted") -> Run:
    reset_tool_state()
    run = Run(
        objective=objective,
        scenario=scenario,
        agents=list(AGENTS),
        status=RunStatus.PLANNING,
    )
    tasks = _call_skill(
        run,
        "compile_task_graph",
        "coordinator",
        {"objective": objective},
        lambda payload: {"tasks": [t.model_dump() for t in compile_graph(payload["objective"])]},
    )
    run.task_graph = [Task.model_validate(t) for t in tasks["tasks"]]
    _call_skill(
        run,
        "assign_work",
        "coordinator",
        {"tasks": tasks["tasks"]},
        lambda payload: {
            "assignments": [
                {"task": t["id"], "owner": t["owner"], "skills": t["required_skills"]}
                for t in payload["tasks"]
            ]
        },
    )
    run.messages.append(
        AgentMessage(
            sender="coordinator",
            receiver="investigator",
            task="tsk_investigate",
            requested_action="collect_and_claim",
            confidence=1.0,
        )
    )

    run.status = RunStatus.INVESTIGATING
    next(t for t in run.task_graph if t.id == "tsk_investigate").status = "running"
    collected = _call_skill(
        run,
        "collect_evidence",
        "investigator",
        {"sources": ["mock_monitoring", "mock_logs", "mock_traces", "mock_config", "mock_ticket"]},
        lambda payload: {
            "evidence_ids": [
                ev.evidence_id
                for src in payload["sources"]
                if (ev := _collect_one(run, src)) is not None
            ]
        },
    )
    by_source = {ev.source: ev for ev in run.evidence}
    config_ev = by_source["mock_config"]
    log_ev = by_source["mock_logs"]
    mon_ev = by_source["mock_monitoring"]
    ticket_ev = by_source["mock_ticket"]

    change_claim = _file_claim(
        run,
        "db.pool.maxSize was reduced from 50 to 8 at 02:14 UTC, causing pool exhaustion",
        [config_ev.evidence_id, log_ev.evidence_id, mon_ev.evidence_id],
        ["trace backend flaked once"],
        0.74,
    )
    stale_claim = _file_claim(
        run,
        "No configuration change occurred in the last 24 hours",
        [ticket_ev.evidence_id],
        ["single on-call note, no config snapshot"],
        0.41,
    )
    run.messages.append(
        AgentMessage(
            sender="investigator",
            receiver="verifier",
            task="tsk_verify",
            claims=[change_claim, stale_claim],
            evidence=collected["evidence_ids"],
            uncertainties=["trace timeout on first attempt"],
            confidence=0.62,
        )
    )
    next(t for t in run.task_graph if t.id == "tsk_investigate").status = "done"

    run.status = RunStatus.VERIFYING
    next(t for t in run.task_graph if t.id == "tsk_verify").status = "running"
    for claim in list(run.claims):
        schema_ok = _call_skill(
            run,
            "validate_schema",
            "verifier",
            {"claim_id": claim.claim_id},
            lambda payload, c=claim: {
                "ok": bool(c.statement and c.evidence_ids and 0 <= c.confidence <= 1)
            },
        )["ok"]
        if not schema_ok:
            _verdict(run, claim, ClaimStatus.REJECTED, "schema", "claim failed schema")
            continue
        cross = _call_skill(
            run,
            "cross_source_verify",
            "verifier",
            {"claim_id": claim.claim_id},
            lambda payload, c=claim: _cross_source(run, c),
        )
        if cross.get("conflict"):
            run.status = RunStatus.CONFLICT
            conflict = Conflict(
                claim_ids=cross["conflict_ids"],
                reason=cross["reason"],
            )
            run.conflicts.append(conflict)
            resolution = _call_skill(
                run,
                "resolve_conflict",
                "verifier",
                {"conflict_id": conflict.conflict_id},
                lambda payload: _resolve(run, conflict),
            )
            conflict.resolution = resolution["resolution"]
            conflict.status = "resolved"
        status = ClaimStatus.SETTLED if cross["ok"] else ClaimStatus.REJECTED
        _verdict(run, claim, status, "cross_source", cross["reason"], claim.evidence_ids)

    next(t for t in run.task_graph if t.id == "tsk_verify").status = "done"
    run.replan_count = _call_skill(
        run,
        "replan",
        "coordinator",
        {"reason": "conflict_resolved"},
        lambda payload: {"replan_count": run.replan_count + 1},
    )["replan_count"]
    run.status = RunStatus.REPLANNED

    settled_ids = [c.claim_id for c in run.claims if c.status is ClaimStatus.SETTLED]
    run.status = RunStatus.EXECUTING
    next(t for t in run.task_graph if t.id == "tsk_remediate").status = "running"
    actions = _call_skill(
        run,
        "draft_remediation",
        "executor",
        {"settled_claim_ids": settled_ids},
        lambda payload: _draft_actions(run),
    )
    for action in run.actions:
        _call_skill(
            run,
            "create_rollback_plan",
            "executor",
            {"action_id": action.action_id},
            lambda payload, a=action: {"rollback": a.rollback},
        )
        decision = _call_skill(
            run,
            "check_policy",
            "executor",
            {"risk": action.risk.value},
            lambda payload, a=action: gate(a.risk),
        )
        if decision["needs_human"]:
            action.status = "awaiting_approval"
            run.status = RunStatus.AWAITING_APPROVAL
            run.risks.append(f"{action.title} blocked at {action.risk.value}")
            continue
        if action.risk is Risk.R2 and not action.rollback:
            action.status = "blocked"
            continue
        executed = _call_skill(
            run,
            "execute_action",
            "executor",
            {"action_id": action.action_id},
            lambda payload, a=action: _execute(a),
        )
        action.status = executed["status"]
        action.receipt = executed.get("receipt", {})
        run.decisions.append(f"executed {action.title}")

    next(t for t in run.task_graph if t.id == "tsk_remediate").status = "done"
    lesson = _call_skill(
        run,
        "capture_experience",
        "coordinator",
        {
            "statement": (
                "Stale ticket notes must lose to config snapshots; "
                "trace timeouts are retryable and must not invent a root cause."
            )
        },
        lambda payload: _lesson(run, payload["statement"]),
    )
    next(t for t in run.task_graph if t.id == "tsk_review").status = "done"
    if any(a.status == "awaiting_approval" for a in run.actions):
        run.status = RunStatus.AWAITING_APPROVAL
    elif any(c.status is ClaimStatus.SETTLED for c in run.claims):
        run.status = RunStatus.SETTLED
    run.updated_at = utcnow()
    run.assumptions.append("Deterministic incident fixture; no live cluster required.")
    _ = actions, lesson
    return run


def _file_claim(
    run: Run, statement: str, evidence_ids: list[str], uncertainties: list[str], confidence: float
) -> str:
    result = _call_skill(
        run,
        "bind_claim",
        "investigator",
        {"statement": statement, "evidence_ids": evidence_ids},
        lambda payload: {
            "claim_id": Claim(
                author="investigator",
                statement=payload["statement"],
                evidence_ids=payload["evidence_ids"],
                uncertainties=uncertainties,
                confidence=confidence,
            ).claim_id
        },
    )
    # bind_claim above created an id without storing; store explicitly
    claim = Claim(
        claim_id=result["claim_id"],
        author="investigator",
        statement=statement,
        evidence_ids=evidence_ids,
        uncertainties=uncertainties,
        confidence=confidence,
    )
    run.claims.append(claim)
    return claim.claim_id


def _cross_source(run: Run, claim: Claim) -> dict[str, Any]:
    config = next((e for e in run.evidence if e.source == "mock_config"), None)
    ticket = next((e for e in run.evidence if e.source == "mock_ticket"), None)
    changed = bool(config and config.raw.get("current") == 8)
    denies_change = "no config" in claim.statement.lower() or "no configuration" in claim.statement.lower()
    if denies_change and changed and ticket:
        other = next(
            c.claim_id
            for c in run.claims
            if c.claim_id != claim.claim_id and "maxSize" in c.statement
        )
        return {
            "ok": False,
            "conflict": True,
            "conflict_ids": [claim.claim_id, other],
            "reason": "ticket note contradicts config snapshot (50 → 8)",
        }
    if "maxSize" in claim.statement and changed and len(claim.evidence_ids) >= 2:
        return {
            "ok": True,
            "conflict": False,
            "reason": "config snapshot + pool timeout logs agree",
        }
    return {"ok": False, "conflict": False, "reason": "insufficient independent sources"}


def _resolve(run: Run, conflict: Conflict) -> dict[str, Any]:
    return {
        "resolution": (
            "Prefer hashed config snapshot over a single on-call sentence. "
            f"Losing claim remains rejected. conflict={conflict.conflict_id}"
        )
    }


def _verdict(
    run: Run,
    claim: Claim,
    status: ClaimStatus,
    layer: str,
    reason: str,
    evidence_ids: list[str] | None = None,
) -> None:
    claim.status = status
    result = _call_skill(
        run,
        "issue_verdict",
        "verifier",
        {"claim_id": claim.claim_id, "status": status.value},
        lambda payload: {
            "verdict_id": Verdict(
                claim_id=payload["claim_id"],
                status=status,
                layer=layer,
                reason=reason,
                evidence_ids=evidence_ids or [],
            ).verdict_id
        },
    )
    run.verdicts.append(
        Verdict(
            verdict_id=result["verdict_id"],
            claim_id=claim.claim_id,
            status=status,
            layer=layer,
            reason=reason,
            evidence_ids=evidence_ids or [],
        )
    )
    run.messages.append(
        AgentMessage(
            sender="verifier",
            receiver="coordinator",
            task="tsk_verify",
            claims=[claim.claim_id],
            requested_action=status.value,
            confidence=0.9 if status is ClaimStatus.SETTLED else 0.85,
        )
    )


def _draft_actions(run: Run) -> dict[str, Any]:
    revert = ActionProposal(
        title="Revert db.pool.maxSize 8 → 50",
        risk=Risk.R2,
        skill="execute_action",
        before_state={"db.pool.maxSize": 8},
        after_state={"db.pool.maxSize": 50},
        rollback=["apply db.pool.maxSize=8", "re-run probe"],
    )
    index = ActionProposal(
        title="Create orders_history(created_at) index",
        risk=Risk.R3,
        skill="execute_action",
        before_state={"index": "absent"},
        after_state={"index": "present"},
        rollback=["DROP INDEX orders_history_created_at"],
    )
    run.actions.extend([revert, index])
    return {"action_ids": [revert.action_id, index.action_id]}


def _execute(action: ActionProposal) -> dict[str, Any]:
    if action.risk is Risk.R3 or action.risk is Risk.R4:
        raise PermissionDenied("R3+ cannot execute without approval")
    receipt = TOOLS["mock_config.apply"]("db.pool.maxSize", 50)
    return {"status": "executed", "receipt": receipt}


def _lesson(run: Run, statement: str) -> dict[str, Any]:
    lesson = Lesson(
        statement=statement,
        epistemic=Epistemic.INFERENCE,
        reuse=True,
        evidence_ids=[e.evidence_id for e in run.evidence if e.source == "mock_config"],
    )
    run.lessons.append(lesson)
    return {"lesson_id": lesson.lesson_id}


def approve(run: Run, action_id: str, actor: str = "human.l2") -> Run:
    action = next(a for a in run.actions if a.action_id == action_id)
    action.status = "approved"
    action.receipt = {"approver": actor, "at": utcnow()}
    if all(a.status != "awaiting_approval" for a in run.actions):
        run.status = RunStatus.SETTLED
    run.updated_at = utcnow()
    return run
