from __future__ import annotations

import re

from pruva.models import Risk, Task
from pruva.planning.graph import validate_dependencies


def classify(objective: str, scenario: str = "") -> str:
    if scenario in {"github_release", "github_pr", "incident", "financial_claim"}:
        return "github_release" if scenario == "github_pr" else scenario
    text = f"{scenario} {objective}".lower()
    if _word(text, ("github", "release", "pull request", "workflow", "ci", "commit")):
        return "github_release"
    if _word(text, ("payout", "invoice", "financial", "理赔", "claim amount")):
        return "financial_claim"
    return "incident"


def _word(text: str, words: tuple[str, ...]) -> bool:
    return any(re.search(rf"\b{re.escape(word)}\b", text) for word in words)


def compile_graph(objective: str, scenario: str = "") -> list[Task]:
    kind = classify(objective, scenario)
    if kind == "github_release":
        tasks = _github(objective)
    elif kind == "financial_claim":
        tasks = _finance(objective)
    else:
        tasks = _incident(objective)
    validate_dependencies(tasks)
    return tasks


def _incident(objective: str) -> list[Task]:
    return [
        Task(
            id="tsk_intake",
            goal=f"Normalize incident: {objective[:80]}",
            owner="coordinator",
            required_skills=["compile_task_graph"],
            status="done",
        ),
        Task(
            id="tsk_metrics",
            goal="Collect monitoring evidence",
            owner="investigator",
            dependencies=["tsk_intake"],
            required_skills=["collect_evidence"],
            required_evidence=["monitoring"],
        ),
        Task(
            id="tsk_config",
            goal="Collect config and ticket evidence",
            owner="investigator",
            dependencies=["tsk_intake"],
            required_skills=["collect_evidence"],
            required_evidence=["config", "ticket"],
        ),
        Task(
            id="tsk_claim",
            goal="File root-cause claims",
            owner="investigator",
            dependencies=["tsk_metrics", "tsk_config"],
            required_skills=["bind_claim"],
        ),
        Task(
            id="tsk_verify",
            goal="Settle or reject claims",
            owner="verifier",
            dependencies=["tsk_claim"],
            required_skills=["validate_schema", "cross_source_verify", "issue_verdict"],
            verification_rule="config_change_admissibility",
        ),
        Task(
            id="tsk_remediate",
            goal="Rollback-aware remediation",
            owner="executor",
            dependencies=["tsk_verify"],
            required_skills=["draft_remediation", "create_rollback_plan", "execute_action"],
            risk=Risk.R2,
            required_permissions=Risk.R2,
        ),
        Task(
            id="tsk_post_verify",
            goal="Verify after-state or rollback",
            owner="verifier",
            dependencies=["tsk_remediate"],
            required_skills=["validate_schema"],
        ),
        Task(
            id="tsk_review",
            goal="Capture experience",
            owner="coordinator",
            dependencies=["tsk_post_verify"],
            required_skills=["capture_experience"],
        ),
    ]


def _github(objective: str) -> list[Task]:
    return [
        Task(
            id="tsk_intake",
            goal=f"Normalize release objective: {objective[:80]}",
            owner="coordinator",
            required_skills=["compile_task_graph"],
            status="done",
        ),
        Task(
            id="tsk_commit",
            goal="Inspect commit",
            owner="investigator",
            dependencies=["tsk_intake"],
            required_skills=["collect_github_evidence"],
            required_evidence=["commit"],
        ),
        Task(
            id="tsk_ci",
            goal="Inspect CI / workflows",
            owner="investigator",
            dependencies=["tsk_intake"],
            required_skills=["verify_ci_status"],
            required_evidence=["workflow"],
        ),
        Task(
            id="tsk_pr",
            goal="Inspect pull request",
            owner="investigator",
            dependencies=["tsk_intake"],
            required_skills=["collect_github_evidence"],
            required_evidence=["pull_request"],
        ),
        Task(
            id="tsk_claim",
            goal="File release-safety claim",
            owner="investigator",
            dependencies=["tsk_commit", "tsk_ci", "tsk_pr"],
            required_skills=["bind_claim", "verify_release_claim"],
        ),
        Task(
            id="tsk_verify",
            goal="Settle release claim",
            owner="verifier",
            dependencies=["tsk_claim"],
            required_skills=["validate_schema", "cross_source_verify", "issue_verdict"],
            verification_rule="github_ci_admissibility",
        ),
        Task(
            id="tsk_promote",
            goal="Promotion plan (R3, no production deploy)",
            owner="executor",
            dependencies=["tsk_verify"],
            required_skills=["draft_remediation", "check_policy"],
            risk=Risk.R3,
            required_permissions=Risk.R3,
        ),
        Task(
            id="tsk_review",
            goal="Capture experience",
            owner="coordinator",
            dependencies=["tsk_promote"],
            required_skills=["capture_experience"],
        ),
    ]


def _finance(objective: str) -> list[Task]:
    return [
        Task(
            id="tsk_intake",
            goal=f"Normalize financial claim: {objective[:80]}",
            owner="coordinator",
            required_skills=["compile_task_graph"],
            status="done",
        ),
        Task(
            id="tsk_extract",
            goal="Extract reported value",
            owner="investigator",
            dependencies=["tsk_intake"],
            required_skills=["bind_claim"],
        ),
        Task(
            id="tsk_sources",
            goal="Collect independent source evidence",
            owner="investigator",
            dependencies=["tsk_intake"],
            required_skills=["collect_evidence"],
            required_evidence=["ledger", "invoice"],
        ),
        Task(
            id="tsk_compare",
            goal="Cross-source comparison",
            owner="verifier",
            dependencies=["tsk_extract", "tsk_sources"],
            required_skills=["cross_source_verify"],
            verification_rule="financial_cross_source",
        ),
        Task(
            id="tsk_verdict",
            goal="Issue verdict",
            owner="verifier",
            dependencies=["tsk_compare"],
            required_skills=["issue_verdict"],
        ),
        Task(
            id="tsk_review",
            goal="Capture experience",
            owner="coordinator",
            dependencies=["tsk_verdict"],
            required_skills=["capture_experience"],
        ),
    ]
