# AgentTeams Mapping

Source of truth: [agentscope-ai/AgentTeams](https://github.com/agentscope-ai/AgentTeams) v1.2.x (Manager–Workers, Team/Leader/Worker/Human CRs, Matrix rooms, MinIO, Higress, Skills delivery).

Pruva does **not** reimplement the collaboration OS. It is the settlement plane those rooms call.

| Our System | AgentTeams Concept | Implementation |
| --- | --- | --- |
| Coordinator | **Manager** | Compiles goal → Team request; does not sit in Team Room. Local: `CoordinatorAgent`. Deploy: Manager CR + persona/skills package. |
| Incident Lead (logical) | **Team Leader** | Owns Team Room scheduling. MVP: Coordinator performs Leader duties in-process; YAML shows a distinct Leader Worker for AgentTeams apply. |
| Investigator | **Worker** (QwenPaw/OpenClaw) | Read-only consumer token; skills assigned via `Worker.spec.skills`. |
| Executor | **Worker** | Effectful tools only through Higress/MCP later; MVP tool contract. |
| Verifier | **Worker** | No write credentials. Distinct permission scope. |
| Shared Context | **MinIO + typed run state** | Evidence files / JSON envelopes. Room chat is a projection, not the source of truth. |
| Task State | **TeamHarness / run object** | `Run.status`, task graph, owner, dependencies. Leader updates; Manager observes. |
| Agent Communication | **Matrix Team Room + structured payload** | Message schema: sender, receiver, task, claims[], evidence[], uncertainties[], requested_action, risk, confidence. |
| Skill Invocation | **Manager→Worker skill delivery + registry** | v1.2.2: custom Skill delivery, `Worker.spec.skills`, hot refresh. Pruva registry is the portable contract; Nacos later. |
| Failure Recovery | **Leader replan + Worker restart policy** | `replan` skill, max 2 cycles, then Human. |
| Human Approval | **Human CR (L1/L2/L3) in Team Room** | R3+ posts approval card; runtime waits. Element UI or Pruva console. |

## Room topology (production)

```
Manager Room: Human + Manager
        │  (Manager talks only to Leader)
        ▼
Team Room: Leader + Investigator + Executor + Verifier + Human
        │
        ├── DMs only for credential-free clarifications
        └── Evidence: MinIO paths referenced by claim.evidence_ids
```

Team Room does **not** include Manager — matching AgentTeams product rule.

## CRD sketch (semi-final)

```yaml
apiVersion: agentteams.io/v1beta1
kind: Team
metadata:
  name: pruva-incident-1
spec:
  leader: pruva-leader
  workers: [pruva-investigator, pruva-executor, pruva-verifier]
---
kind: Worker
metadata:
  name: pruva-verifier
spec:
  skills: [validate-schema, cross-source-verify, resolve-conflict, issue-verdict]
  # no effectful MCP servers
```

## Why this mapping is not forced

OpsPilot already used AgentTeams as an *ops app*. Pruva uses AgentTeams as the *collaboration fabric* and adds objects AgentTeams does not define: Claim, Evidence grade, Conflict, Verdict, Admissibility floor.

If we only wrapped four chat bots, we would have failed this document.
