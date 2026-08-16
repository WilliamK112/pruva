from __future__ import annotations

import time
from typing import Any, Callable

from pruva.collaboration import get_backend
from pruva.models import (
    ActionProposal,
    AgentMessage,
    Approval,
    Claim,
    ClaimStatus,
    Conflict,
    Epistemic,
    Evidence,
    EvidenceGrade,
    Lesson,
    Risk,
    Run,
    RunStatus,
    Span,
    utcnow,
)
from pruva.identity import allow_tool
from pruva.otel import genai_attrs, mark_error, mark_ok, setup_tracer
from pruva.planning import compile_graph
from pruva.policy import gate
from pruva.registry import PermissionDenied, invoke
from pruva.tools import TOOLS, ToolError, probe_health, reset_tool_state
from pruva.verification import evaluate_claim

AGENTS = {
    "coordinator": Risk.R0,
    "investigator": Risk.R0,
    "executor": Risk.R2,
    "verifier": Risk.R0,
}


def _call_skill(
    run: Run,
    name: str,
    agent: str,
    payload: dict[str, Any],
    fn: Callable[[dict[str, Any]], dict[str, Any]],
    task_id: str = "",
) -> dict[str, Any]:
    started = time.perf_counter()
    tracer = setup_tracer()
    attributes = genai_attrs(
        run_id=run.run_id, agent_id=agent, skill_id=name, task_id=task_id
    )
    with tracer.start_as_current_span(f"pruva.skill.{name}", attributes=attributes) as otel_span:
        try:
            result = invoke(name, agent, AGENTS[agent], payload, fn)
            latency = int((time.perf_counter() - started) * 1000)
            mark_ok(otel_span, **{"pruva.status": "ok", "pruva.latency_ms": latency})
            run.traces.append(
                Span(
                    run_id=run.run_id,
                    agent_id=agent,
                    skill_id=name,
                    task_id=task_id,
                    input=payload,
                    output={k: result[k] for k in result if k != "raw"},
                    latency_ms=latency,
                    status="ok",
                )
            )
            return result
        except Exception as exc:
            latency = int((time.perf_counter() - started) * 1000)
            mark_error(otel_span, exc)
            run.traces.append(
                Span(
                    run_id=run.run_id,
                    agent_id=agent,
                    skill_id=name,
                    task_id=task_id,
                    input=payload,
                    latency_ms=latency,
                    status="error",
                    error_type=type(exc).__name__,
                    error_message=str(exc),
                )
            )
            raise


def _mark(run: Run, task_id: str, status: str) -> None:
    for task in run.task_graph:
        if task.id == task_id:
            task.status = status


def _collect_one(run: Run, source: str, grade: EvidenceGrade = EvidenceGrade.B) -> Evidence | None:
    allow_tool("investigator", source)
    tool = TOOLS[source]
    retries = 0
    tracer = setup_tracer()
    while True:
        started = time.perf_counter()
        attributes = genai_attrs(
            run_id=run.run_id,
            agent_id="investigator",
            skill_id="collect_evidence",
            tool_name=source,
        )
        with tracer.start_as_current_span(f"pruva.tool.{source}", attributes=attributes) as otel_span:
            try:
                result = tool() if source != "mock_traces" else tool(run.run_id)
                evidence = Evidence(
                    source=source,
                    kind="api_result",
                    pointer=f"tool://{source}/{result['digest']}",
                    digest=result["digest"],
                    content_hash=result["digest"],
                    summary=str(result["data"])[:240],
                    collected_by="investigator",
                    authority_grade=EvidenceGrade.A if source == "mock_config" else grade,
                    raw_reference=f"tool://{source}",
                    raw=result["data"],
                )
                run.evidence.append(evidence)
                latency = int((time.perf_counter() - started) * 1000)
                mark_ok(otel_span, **{"pruva.status": "ok", "pruva.latency_ms": latency})
                run.traces.append(
                    Span(
                        run_id=run.run_id,
                        agent_id="investigator",
                        skill_id="collect_evidence",
                        tool_name=source,
                        output={"evidence_id": evidence.evidence_id},
                        latency_ms=latency,
                        retry_count=retries,
                        evidence=[evidence.evidence_id],
                    )
                )
                return evidence
            except ToolError as exc:
                retries += 1
                latency = int((time.perf_counter() - started) * 1000)
                mark_error(otel_span, exc)
                run.traces.append(
                    Span(
                        run_id=run.run_id,
                        agent_id="investigator",
                        skill_id="collect_evidence",
                        tool_name=source,
                        latency_ms=latency,
                        status="error",
                        retry_count=retries,
                        error_type=exc.error_type,
                        error_message=str(exc),
                    )
                )
                if retries > 1 or not exc.retryable:
                    return None


def execute_run(
    objective: str,
    scenario: str = "db_pool_exhausted",
    collaboration: str = "local",
    github: dict[str, Any] | None = None,
    plants: list[str] | None = None,
) -> Run:
    if scenario in {"github_release", "github_pr"} or (
        github is not None and scenario != "db_pool_exhausted"
    ):
        return execute_github_run(objective, github or {}, collaboration=collaboration)
    return execute_incident_run(objective, scenario, collaboration=collaboration, plants=plants)


def execute_incident_run(
    objective: str,
    scenario: str = "db_pool_exhausted",
    collaboration: str = "local",
    plants: list[str] | None = None,
) -> Run:
    if plants is None:
        plants = ["trace_timeout", "stale_ticket_conflict", "r3_index"]
    reset_tool_state()
    backend = get_backend(collaboration)
    run = Run(
        objective=objective,
        scenario=scenario,
        agents=list(AGENTS),
        status=RunStatus.PLANNING,
        collaboration=backend.name,
    )
    backend.create_team(run)
    tasks = _call_skill(
        run,
        "compile_task_graph",
        "coordinator",
        {"objective": objective},
        lambda payload: {
            "tasks": [t.model_dump() for t in compile_graph(payload["objective"], scenario)]
        },
    )
    from pruva.models import Task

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
    backend.assign_task(run, "tsk_metrics", "investigator")

    run.status = RunStatus.INVESTIGATING
    _mark(run, "tsk_metrics", "running")
    sources = ["mock_monitoring", "mock_config"]
    if "empty_logs" not in plants:
        sources.append("mock_logs")
    if "trace_timeout" in plants or "timeout_once" in plants:
        sources.append("mock_traces")
    if "stale_ticket_conflict" in plants or "two_root_causes" in plants:
        sources.append("mock_ticket")
    collected = _call_skill(
        run,
        "collect_evidence",
        "investigator",
        {"sources": sources},
        lambda payload: {
            "evidence_ids": [
                ev.evidence_id
                for src in payload["sources"]
                if (ev := _collect_one(run, src)) is not None
            ]
        },
    )
    _mark(run, "tsk_metrics", "done")
    _mark(run, "tsk_config", "done")
    by_source = {ev.source: ev for ev in run.evidence}
    change_ids = [
        by_source[src].evidence_id
        for src in ("mock_config", "mock_logs", "mock_monitoring")
        if src in by_source
    ]
    change_id = _file_claim(
        run,
        "db.pool.maxSize was reduced from 50 to 8 at 02:14 UTC, causing pool exhaustion",
        change_ids,
        ["trace backend flaked once"] if "mock_traces" in sources else [],
        0.74,
        claim_type="config_change",
    )
    stale_id = None
    if "mock_ticket" in by_source:
        stale_id = _file_claim(
            run,
            "No configuration change occurred in the last 24 hours",
            [by_source["mock_ticket"].evidence_id],
            ["single on-call note, no config snapshot"],
            0.41,
            claim_type="no_change_assertion",
            risk=Risk.R0,
        )
    _mark(run, "tsk_claim", "done")
    backend.send_message(
        run,
        AgentMessage(
            sender="investigator",
            receiver="verifier",
            task="tsk_verify",
            claims=[x for x in [change_id, stale_id] if x],
            evidence=collected["evidence_ids"],
            uncertainties=["trace timeout on first attempt"] if "mock_traces" in sources else [],
            confidence=0.62,
        ),
    )

    run.status = RunStatus.VERIFYING
    _mark(run, "tsk_verify", "running")
    _settle_all(run)
    _mark(run, "tsk_verify", "done")
    if run.conflicts:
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
    _mark(run, "tsk_remediate", "running")
    _call_skill(
        run,
        "draft_remediation",
        "executor",
        {"settled_claim_ids": settled_ids},
        lambda payload: _draft_incident_actions(run, plants),
    )
    _execute_actions(run, backend)
    _mark(run, "tsk_remediate", "done")
    _post_verify_incident(run, plants)
    _mark(run, "tsk_post_verify", "done")
    _call_skill(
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
    _mark(run, "tsk_review", "done")
    _finalize(run)
    return run


def execute_github_run(
    objective: str,
    github: dict[str, Any],
    collaboration: str = "local",
) -> Run:
    from pruva.tools_github import GitHubError, collect_release_bundle

    backend = get_backend(collaboration)
    owner = github.get("owner", "WilliamK112")
    repo = github.get("repo", "pruva")
    ref = github.get("ref", "main")
    fixture = github.get("fixture")
    run = Run(
        objective=objective,
        scenario="github_release",
        agents=list(AGENTS),
        status=RunStatus.PLANNING,
        collaboration=backend.name,
    )
    backend.create_team(run)
    tasks = compile_graph(objective, "github_release")
    run.task_graph = tasks
    _call_skill(
        run,
        "compile_task_graph",
        "coordinator",
        {"objective": objective},
        lambda payload: {"tasks": [t.model_dump() for t in tasks]},
    )
    run.status = RunStatus.INVESTIGATING
    try:
        bundle = fixture or collect_release_bundle(owner, repo, ref, github.get("pr"))
    except GitHubError as exc:
        run.status = RunStatus.BLOCKED
        run.risks.append(f"github_error:{exc.status}")
        _finalize(run)
        return run

    def _ev(source: str, data: dict[str, Any], grade: EvidenceGrade) -> Evidence:
        allow_tool("investigator", source)
        digest = str(data.get("sha") or data.get("state") or source)
        item = Evidence(
            source=source,
            kind="github_api",
            pointer=str(data.get("html_url") or f"github://{owner}/{repo}/{source}"),
            digest=digest[:16],
            content_hash=digest[:16],
            summary=str(data)[:240],
            collected_by="investigator",
            authority_grade=grade,
            raw_reference=f"https://api.github.com/repos/{owner}/{repo}",
            raw=data,
        )
        run.evidence.append(item)
        return item

    commit_ev = _ev("github_commit", bundle.get("commit") or {}, EvidenceGrade.A)
    ci_ev = _ev("github_workflow", bundle.get("workflow") or {}, EvidenceGrade.A)
    _ev("github_files", bundle.get("files") or {}, EvidenceGrade.B)
    if bundle.get("pull_request"):
        _ev("github_pr", bundle["pull_request"], EvidenceGrade.B)
    _mark(run, "tsk_commit", "done")
    _mark(run, "tsk_ci", "done")
    _mark(run, "tsk_pr", "done")
    _call_skill(
        run,
        "collect_github_evidence",
        "investigator",
        {"owner": owner, "repo": repo},
        lambda payload: {"evidence_ids": [commit_ev.evidence_id, ci_ev.evidence_id]},
    )
    ci_state = (bundle.get("workflow") or {}).get("state")
    sha = (bundle.get("commit") or {}).get("sha", ref)
    _file_claim(
        run,
        f"Commit {sha} passed required CI and is safe to promote.",
        [commit_ev.evidence_id, ci_ev.evidence_id],
        [] if ci_state == "success" else [f"ci_state={ci_state}"],
        0.8 if ci_state == "success" else 0.35,
        claim_type="ci_passed",
        risk=Risk.R3,
    )
    _mark(run, "tsk_claim", "done")
    _call_skill(
        run,
        "verify_ci_status",
        "investigator",
        {"state": ci_state or "unknown"},
        lambda payload: {"ok": payload["state"] == "success", "state": payload["state"]},
    )
    _call_skill(
        run,
        "verify_release_claim",
        "investigator",
        {"sha": sha},
        lambda payload: {"claim_ready": True, "sha": payload["sha"]},
    )
    run.status = RunStatus.VERIFYING
    _settle_all(run)
    _mark(run, "tsk_verify", "done")
    if any(c.status is ClaimStatus.SETTLED for c in run.claims):
        promote = ActionProposal(
            title=f"Promote {owner}/{repo}@{sha[:8]} (no production deploy)",
            risk=Risk.R3,
            skill="execute_action",
            before_state={"env": "staging"},
            after_state={"env": "prod-candidate"},
            expected_state={"env": "prod-candidate"},
            rollback=["leave staging unchanged"],
            required_approvers=1,
        )
        run.actions.append(promote)
        _call_skill(
            run,
            "draft_remediation",
            "executor",
            {"settled_claim_ids": [c.claim_id for c in run.claims if c.status is ClaimStatus.SETTLED]},
            lambda payload: {"action_ids": [promote.action_id]},
        )
        _execute_actions(run, backend)
    _mark(run, "tsk_promote", "done")
    _call_skill(
        run,
        "capture_experience",
        "coordinator",
        {"statement": "Release promotion is R3; CI success is necessary but not sufficient without human approval."},
        lambda payload: _lesson(run, payload["statement"]),
    )
    _mark(run, "tsk_review", "done")
    _finalize(run)
    return run


def _settle_all(run: Run) -> None:
    for claim in list(run.claims):
        schema = _call_skill(
            run,
            "validate_schema",
            "verifier",
            {"claim_id": claim.claim_id},
            lambda payload, c=claim: {"ok": evaluate_claim(run, c)["layer"] != "schema" or evaluate_claim(run, c)["ok"]},
        )
        result = evaluate_claim(run, claim)
        if result.get("conflict"):
            run.status = RunStatus.CONFLICT
            conflict = Conflict(claim_ids=[x for x in result["conflict_ids"] if x], reason=result["reason"])
            run.conflicts.append(conflict)
            resolution = _call_skill(
                run,
                "resolve_conflict",
                "verifier",
                {"conflict_id": conflict.conflict_id},
                lambda payload, cfl=conflict: {
                    "resolution": (
                        "Prefer hashed config snapshot over a single on-call sentence. "
                        f"Losing claim remains rejected. conflict={cfl.conflict_id}"
                    )
                },
            )
            conflict.resolution = resolution["resolution"]
            conflict.status = "resolved"
        _call_skill(
            run,
            "cross_source_verify",
            "verifier",
            {"claim_id": claim.claim_id},
            lambda payload, r=result: {"ok": r["ok"]},
        )
        _verdict(run, claim, result["status"], result["layer"], result["reason"], claim.evidence_ids)
        _ = schema


def _execute_actions(run: Run, backend: Any) -> None:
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
            backend.request_human_approval(run, action.action_id, action.title)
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
        action.execution_receipt = executed.get("receipt", {})
        action.receipt = action.execution_receipt
        run.decisions.append(f"executed {action.title}")


def _post_verify_incident(run: Run, plants: list[str] | None = None) -> None:
    plants = plants or []
    executed = next((a for a in run.actions if a.status == "executed"), None)
    if not executed:
        _mark(run, "tsk_post_verify", "skipped")
        return
    if "post_exec_probe_fail" in plants or "wrong_after_state" in plants:
        from pruva.tools import WORLD

        WORLD["health"] = "degraded"
    allow_tool("verifier", "mock_probe")
    probe = probe_health()["data"]
    expected = executed.expected_state or {"health": "ok"}
    ok = probe.get("status") == expected.get("health", "ok")
    executed.verification_receipt = {"probe": probe, "ok": ok}
    if ok:
        return
    allow_tool("executor", "mock_config.apply")
    rollback = TOOLS["mock_config.apply"]("db.pool.maxSize", executed.before_state.get("db.pool.maxSize", 8))
    executed.status = "rolled_back"
    executed.rollback_receipt = rollback
    run.risks.append("post_exec_verify_failed_rollback")


def _file_claim(
    run: Run,
    statement: str,
    evidence_ids: list[str],
    uncertainties: list[str],
    confidence: float,
    claim_type: str = "generic",
    risk: Risk = Risk.R0,
) -> str:
    claim = Claim(
        author="investigator",
        statement=statement,
        claim_type=claim_type,
        evidence_ids=evidence_ids,
        uncertainties=uncertainties,
        confidence=confidence,
        risk=risk,
    )
    result = _call_skill(
        run,
        "bind_claim",
        "investigator",
        {"statement": statement, "evidence_ids": evidence_ids},
        lambda payload: {"claim_id": claim.claim_id},
    )
    claim.claim_id = result["claim_id"]
    run.claims.append(claim)
    return claim.claim_id


def _verdict(
    run: Run,
    claim: Claim,
    status: ClaimStatus,
    layer: str,
    reason: str,
    evidence_ids: list[str] | None = None,
) -> None:
    claim.status = status
    from pruva.models import Verdict

    verdict = Verdict(
        claim_id=claim.claim_id,
        status=status,
        layer=layer,
        reason=reason,
        evidence_ids=evidence_ids or [],
    )
    _call_skill(
        run,
        "issue_verdict",
        "verifier",
        {"claim_id": claim.claim_id, "status": status.value},
        lambda payload: {"verdict_id": verdict.verdict_id},
    )
    run.verdicts.append(verdict)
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


def _draft_incident_actions(run: Run, plants: list[str] | None = None) -> dict[str, Any]:
    plants = plants or []
    ids: list[str] = []
    if any(c.status is ClaimStatus.SETTLED for c in run.claims):
        revert = ActionProposal(
            title="Revert db.pool.maxSize 8 → 50",
            risk=Risk.R2,
            skill="execute_action",
            before_state={"db.pool.maxSize": 8, "health": "degraded"},
            after_state={"db.pool.maxSize": 50, "health": "ok"},
            expected_state={"health": "ok"},
            rollback=["apply db.pool.maxSize=8", "re-run probe"],
        )
        run.actions.append(revert)
        ids.append(revert.action_id)
    if "r3_index" in plants or "r3_without_approval" in plants:
        index = ActionProposal(
            title="Create orders_history(created_at) index",
            risk=Risk.R3,
            skill="execute_action",
            before_state={"index": "absent"},
            after_state={"index": "present"},
            expected_state={"index": "present"},
            rollback=["DROP INDEX orders_history_created_at"],
            required_approvers=1,
        )
        run.actions.append(index)
        ids.append(index.action_id)
    return {"action_ids": ids}


def _execute(action: ActionProposal) -> dict[str, Any]:
    if action.risk in {Risk.R3, Risk.R4}:
        raise PermissionDenied("R3+ cannot execute without approval")
    allow_tool("executor", "mock_config.apply")
    receipt = TOOLS["mock_config.apply"]("db.pool.maxSize", 50)
    return {"status": "executed", "receipt": receipt}


def _lesson(run: Run, statement: str) -> dict[str, Any]:
    lesson = Lesson(
        statement=statement,
        epistemic=Epistemic.INFERENCE,
        reuse=True,
        evidence_ids=[e.evidence_id for e in run.evidence[:1]],
    )
    run.lessons.append(lesson)
    return {"lesson_id": lesson.lesson_id}


def _finalize(run: Run) -> None:
    if any(a.status == "awaiting_approval" for a in run.actions):
        run.status = RunStatus.AWAITING_APPROVAL
    elif any(a.status == "rolled_back" for a in run.actions):
        run.status = RunStatus.REJECTED
    elif any(c.status is ClaimStatus.SETTLED for c in run.claims):
        run.status = RunStatus.SETTLED
    else:
        run.status = RunStatus.REJECTED
    run.updated_at = utcnow()
    run.assumptions.append("Deterministic fixtures remain first-class; live tools are optional.")


def approve(run: Run, action_id: str, actor: str = "human.l2") -> Run:
    return decide_approval(run, action_id, actor, "approved")


def reject(run: Run, action_id: str, actor: str = "human.l2") -> Run:
    return decide_approval(run, action_id, actor, "rejected")


def expire(run: Run, action_id: str, actor: str = "system") -> Run:
    return decide_approval(run, action_id, actor, "expired")


def decide_approval(run: Run, action_id: str, actor: str, decision: str) -> Run:
    action = next(a for a in run.actions if a.action_id == action_id)
    record = Approval(action_id=action_id, actor=actor, decision=decision)
    action.approvals.append(record)
    approved = [a for a in action.approvals if a.decision == "approved"]
    if decision in {"rejected", "expired"}:
        action.status = decision
    elif len(approved) >= action.required_approvers:
        action.status = "approved"
    else:
        action.status = "awaiting_approval"
    if all(a.status != "awaiting_approval" for a in run.actions):
        if any(a.status == "rejected" for a in run.actions) and not any(
            a.status in {"executed", "approved"} for a in run.actions if a.risk is Risk.R2
        ):
            run.status = RunStatus.REJECTED
        else:
            run.status = RunStatus.SETTLED
    run.updated_at = utcnow()
    return run
