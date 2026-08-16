# AgentTeams Mapping

Source of truth: [agentscope-ai/AgentTeams](https://github.com/agentscope-ai/AgentTeams) v1.2
(`docs/usage/resource-management.md`). Old `spec.leader` / `spec.workers` Team fields are retired.

Pruva does **not** reimplement the collaboration OS. It is the settlement plane those rooms call.

| Pruva role | AgentTeams CR | Notes |
| --- | --- | --- |
| Coordinator | **Manager** | Compiles goal → Team request. Not a Team Room member. |
| Incident Lead | **Worker** `role: team_leader` | Owns scheduling in the Team Room. |
| Investigator | **Worker** | Read-only evidence skills. |
| Verifier | **Worker** | No write credentials. Distinct skill set. |
| Executor | **Worker** | Effectful skills only after verdict + policy. |
| Human L2 | **Human** `permissionLevel: 2` | R3+ approval. |
| Shared evidence | MinIO URI mapping | `minio://pruva-evidence/{run}/{evidence}` until a live bucket exists. |
| Messages | Matrix Team Room payload | Typed `AgentMessage` (claims, evidence, uncertainties). |

## Live apply status

```
Adapter implemented
Manifest validated against agentteams.io/v1beta1
Live cluster execution pending environment
```

This machine: `agt` CLI not found; Docker daemon not running; `kubectl` not found.
`pruva agentteams validate` checks schema. `pruva agentteams apply-status` calls
`agt apply -f examples/agentteams/pruva-team.yaml` **only if** `agt` is on PATH.
It never fakes a successful apply.

## Room topology

```
Manager Room: Human + Manager
        │  (Manager talks only to Leader)
        ▼
Team Room: Leader + Investigator + Executor + Verifier + Human
```

Team Room does **not** include Manager — AgentTeams product rule.

## Current Team CR (v1.2)

See `examples/agentteams/pruva-team.yaml`:

- Worker requires `spec.model`
- Team uses `spec.workerMembers` with exactly one `role: team_leader`
- Human uses `displayName` + `permissionLevel` (not `tier`)

## Why AgentTeams

AgentTeams is collaboration fabric (who works with whom).
Pruva is the settlement plane (whether a claim may become an action).
They solve orthogonal infrastructure problems.
