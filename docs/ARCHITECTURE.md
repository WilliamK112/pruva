# Architecture

Pruva is a **settlement plane**. AgentTeams is the **collaboration plane**. They compose; they do not replace each other.

```
Client (CLI / Web / Element Room)
        │
        ▼
API Gateway (FastAPI)
        │
        ▼
AgentTeams Collaboration Layer
  Manager ──creates──► Team + Leader + Workers + Human
        │
        ▼
Pruva Coordinator (maps to Manager policy)
        │
        ▼
Dynamic Task Graph
 ┌──────────┼──────────┬──────────┐
 ▼          ▼          ▼          ▼
Investigator  Executor  Verifier  (optional Risk Worker)
   │           │          │
   ▼           ▼          ▼
Skill Registry ──► Tool / MCP contract ──► External systems
        │
        ▼
Shared State (Run / Claims / Evidence / Conflicts / Verdicts)
        │
        ├── Memory (working / run / long-term lessons)
        ├── Policy Engine (R0–R4, permissions)
        ├── Evidence Store
        └── Observability (trace / log / metrics)
```

## Component responsibilities

| Layer | Responsibility | MVP |
| --- | --- | --- |
| Client | Submit task, approve R3+, inspect graph | FastAPI + web console |
| API Gateway | Auth-less local API, run CRUD | FastAPI |
| AgentTeams layer | Rooms, Worker lifecycle, skill delivery | Mapping + YAML specs; local runtime emulates contracts |
| Coordinator | Goal → task graph, assignment, replan | `runtime/coordinator.py` |
| Specialist agents | Bounded roles, typed messages only | `agents/` |
| Skill Registry | Discover, authz, schema, invoke, trace | `skills/registry.yaml` + `runtime/registry.py` |
| Tool / MCP | Protocol-replaceable connectors | `tools/` + `docs/TOOL_CONTRACT.md` |
| Shared State | Single structured run object | SQLite JSON |
| Memory | Lessons with epistemic status | `memory/` |
| Policy | Risk, permission, approval | `policies/` |
| Verifier | Pyramid, not “looks good” | `verification/` |
| Execution | Effect + checkpoint + rollback plan | `runtime/execution.py` |
| Evidence Store | Hash, source, pointer | `runtime/evidence.py` |
| Observability | OTel-shaped spans | `observability/` |

## Why not Kubernetes / Nacos / RocketMQ today

They do not raise competition score, demo clarity, or proof for the settlement thesis. Interfaces are documented so they can be swapped in semi-finals.

## Data model (core)

```json
{
  "run_id": "run_...",
  "objective": "...",
  "status": "VERIFYING",
  "task_graph": [],
  "agents": [],
  "claims": [],
  "evidence": [],
  "conflicts": [],
  "verdicts": [],
  "decisions": [],
  "risks": [],
  "approvals": [],
  "traces": [],
  "lessons": []
}
```

A **claim** is the unit of settlement:

```json
{
  "claim_id": "clm_...",
  "author": "investigator",
  "statement": "db.pool.maxSize was reduced from 50 to 8 at 02:14 UTC",
  "confidence": 0.71,
  "risk": "R1",
  "evidence_ids": ["ev_1", "ev_2"],
  "uncertainties": ["change ticket owner missing"],
  "status": "UNSETTLED"
}
```

## Control vs data plane

- Control: Coordinator + Policy + Verifier (who may proceed)
- Data: Evidence blobs, tool payloads, MinIO-equivalent files
- Collaboration: AgentTeams rooms (human-visible narrative)
- Settlement: Pruva objects (machine-checkable)

Agents must not pass only a natural-language blob. The room message is a projection of the typed payload.

## Model abstraction

`ModelProvider` is optional. Settlement must succeed on deterministic fixtures so the demo cannot be killed by an API outage. Providers conceptually: OpenAI, Anthropic, Gemini, Qwen, DeepSeek.
