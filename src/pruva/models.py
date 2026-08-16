from __future__ import annotations

from datetime import datetime, timezone
from enum import Enum
from typing import Any
from uuid import uuid4

from pydantic import BaseModel, Field


def _id(prefix: str) -> str:
    return f"{prefix}_{uuid4().hex[:10]}"


def utcnow() -> str:
    return datetime.now(timezone.utc).isoformat()


class Risk(str, Enum):
    R0 = "R0"
    R1 = "R1"
    R2 = "R2"
    R3 = "R3"
    R4 = "R4"


class RunStatus(str, Enum):
    INTAKE = "INTAKE"
    PLANNING = "PLANNING"
    INVESTIGATING = "INVESTIGATING"
    VERIFYING = "VERIFYING"
    CONFLICT = "CONFLICT"
    REPLANNED = "REPLANNED"
    AWAITING_APPROVAL = "AWAITING_APPROVAL"
    EXECUTING = "EXECUTING"
    SETTLED = "SETTLED"
    BLOCKED = "BLOCKED"
    REJECTED = "REJECTED"


class ClaimStatus(str, Enum):
    UNSETTLED = "UNSETTLED"
    SETTLED = "SETTLED"
    REJECTED = "REJECTED"
    ESCALATED = "ESCALATED"


class Epistemic(str, Enum):
    FACT = "fact"
    INFERENCE = "inference"
    OPEN_QUESTION = "open_question"
    UNVERIFIED = "unverified"


class EvidenceGrade(str, Enum):
    A = "A"  # authoritative / direct
    B = "B"  # strong independent
    C = "C"  # secondary / indirect
    D = "D"  # agent inference


class AgentMessage(BaseModel):
    sender: str
    receiver: str
    task: str
    claims: list[str] = Field(default_factory=list)
    evidence: list[str] = Field(default_factory=list)
    uncertainties: list[str] = Field(default_factory=list)
    requested_action: str = ""
    risk: Risk = Risk.R0
    confidence: float = 0.0


class Evidence(BaseModel):
    evidence_id: str = Field(default_factory=lambda: _id("ev"))
    source: str
    kind: str
    pointer: str
    digest: str
    content_hash: str = ""
    summary: str
    collected_by: str
    created_at: str = Field(default_factory=utcnow)
    timestamp: str = Field(default_factory=utcnow)
    authority_grade: EvidenceGrade = EvidenceGrade.B
    freshness: str = "fresh"
    raw_reference: str = ""
    raw: dict[str, Any] = Field(default_factory=dict)


class Claim(BaseModel):
    claim_id: str = Field(default_factory=lambda: _id("clm"))
    author: str
    statement: str
    claim_type: str = "generic"
    confidence: float
    risk: Risk = Risk.R0
    evidence_ids: list[str] = Field(default_factory=list)
    uncertainties: list[str] = Field(default_factory=list)
    status: ClaimStatus = ClaimStatus.UNSETTLED
    created_at: str = Field(default_factory=utcnow)


class Conflict(BaseModel):
    conflict_id: str = Field(default_factory=lambda: _id("cfl"))
    claim_ids: list[str]
    reason: str
    resolution: str = ""
    status: str = "open"


class Verdict(BaseModel):
    verdict_id: str = Field(default_factory=lambda: _id("vrd"))
    claim_id: str
    status: ClaimStatus
    layer: str
    reason: str
    evidence_ids: list[str] = Field(default_factory=list)
    created_at: str = Field(default_factory=utcnow)


class Task(BaseModel):
    id: str = Field(default_factory=lambda: _id("tsk"))
    goal: str
    owner: str
    dependencies: list[str] = Field(default_factory=list)
    priority: int = 1
    risk: Risk = Risk.R0
    required_skills: list[str] = Field(default_factory=list)
    required_permissions: Risk = Risk.R0
    required_evidence: list[str] = Field(default_factory=list)
    verification_rule: str = "pyramid"
    retry_policy: dict[str, Any] = Field(default_factory=lambda: {"max": 2})
    fallback: str = "escalate"
    status: str = "pending"


class Approval(BaseModel):
    approval_id: str = Field(default_factory=lambda: _id("apr"))
    action_id: str
    actor: str
    decision: str = "approved"
    at: str = Field(default_factory=utcnow)


class ActionProposal(BaseModel):
    action_id: str = Field(default_factory=lambda: _id("act"))
    title: str
    risk: Risk
    skill: str
    before_state: dict[str, Any] = Field(default_factory=dict)
    after_state: dict[str, Any] = Field(default_factory=dict)
    expected_state: dict[str, Any] = Field(default_factory=dict)
    rollback: list[str] = Field(default_factory=list)
    status: str = "proposed"
    required_approvers: int = 1
    approvals: list[Approval] = Field(default_factory=list)
    receipt: dict[str, Any] = Field(default_factory=dict)
    execution_receipt: dict[str, Any] = Field(default_factory=dict)
    verification_receipt: dict[str, Any] = Field(default_factory=dict)
    rollback_receipt: dict[str, Any] = Field(default_factory=dict)


class Span(BaseModel):
    span_id: str = Field(default_factory=lambda: _id("spn"))
    run_id: str
    task_id: str = ""
    agent_id: str
    skill_id: str
    tool_name: str = ""
    input: dict[str, Any] = Field(default_factory=dict)
    output: dict[str, Any] = Field(default_factory=dict)
    start_time: str = Field(default_factory=utcnow)
    end_time: str = Field(default_factory=utcnow)
    latency_ms: int = 0
    token_input: int = 0
    token_output: int = 0
    estimated_cost: float = 0.0
    status: str = "ok"
    retry_count: int = 0
    confidence: float = 0.0
    verification_status: str = ""
    error_type: str = ""
    error_message: str = ""
    human_approval: bool = False
    rollback: bool = False
    evidence: list[str] = Field(default_factory=list)


class Lesson(BaseModel):
    lesson_id: str = Field(default_factory=lambda: _id("lsn"))
    statement: str
    epistemic: Epistemic = Epistemic.UNVERIFIED
    reuse: bool = False
    evidence_ids: list[str] = Field(default_factory=list)
    created_at: str = Field(default_factory=utcnow)


class Run(BaseModel):
    run_id: str = Field(default_factory=lambda: _id("run"))
    objective: str
    status: RunStatus = RunStatus.INTAKE
    scenario: str = "db_pool_exhausted"
    agents: list[str] = Field(default_factory=list)
    task_graph: list[Task] = Field(default_factory=list)
    evidence: list[Evidence] = Field(default_factory=list)
    claims: list[Claim] = Field(default_factory=list)
    conflicts: list[Conflict] = Field(default_factory=list)
    verdicts: list[Verdict] = Field(default_factory=list)
    actions: list[ActionProposal] = Field(default_factory=list)
    messages: list[AgentMessage] = Field(default_factory=list)
    traces: list[Span] = Field(default_factory=list)
    lessons: list[Lesson] = Field(default_factory=list)
    assumptions: list[str] = Field(default_factory=list)
    decisions: list[str] = Field(default_factory=list)
    risks: list[str] = Field(default_factory=list)
    collaboration: str = "local"
    replan_count: int = 0
    created_at: str = Field(default_factory=utcnow)
    updated_at: str = Field(default_factory=utcnow)
