# Skill Catalog

Skills are reusable capability abstractions. They are not prompts and not raw tool calls.

Invocation path:

```
discover → check permission → check input schema → invoke
        → validate output → emit evidence/audit → record trace
```

Registry file: `skills/registry.yaml`.

## Catalog

| name | version | used_by | purpose |
| --- | --- | --- | --- |
| compile_task_graph | 0.1.0 | Coordinator | Goal → dependency-aware tasks |
| assign_work | 0.1.0 | Coordinator | Bind task to agent + required skills |
| replan | 0.1.0 | Coordinator | Rebuild graph after verdict/conflict |
| collect_evidence | 0.1.0 | Investigator | Pull tool observations into Evidence |
| bind_claim | 0.1.0 | Investigator | Attach evidence + uncertainties to a Claim |
| search_runbooks | 0.1.0 | Investigator | File-local runbook lookup (RAG later) |
| draft_remediation | 0.1.0 | Executor | Action proposal from settled claims |
| create_rollback_plan | 0.1.0 | Executor | before/after + undo steps |
| execute_action | 0.1.0 | Executor | Gated effect + receipt |
| validate_schema | 0.1.0 | Verifier | Deterministic JSON Schema / required fields |
| cross_source_verify | 0.1.0 | Verifier | Compare two independent sources |
| resolve_conflict | 0.1.0 | Verifier | Evidence comparison, not coin-flip |
| issue_verdict | 0.1.0 | Verifier | Write settled/rejected/escalate |
| check_policy | 0.1.0 | Coordinator, Executor | R0–R4 + permission |
| capture_experience | 0.1.0 | Coordinator | Post-run lessons with epistemic status |

Each Skill directory contains `SKILL.md` with the full contract (input/output schema, permissions, retry, fallback, audit events, versioning).

## Engineering system (lightweight)

- **version:** semver in registry
- **compatibility:** `requires_runtime: ">=0.1"`
- **quality:** unit tests per skill; no fake success rates
- **rollback:** pin `version` on the Worker; registry keeps previous yaml
- **permissions:** `required_permissions` checked before invoke
- **logging:** every invoke writes an OTel-shaped span

## Reusability proof

The same `cross_source_verify` + `issue_verdict` + `check_policy` skills serve:

- incident response (this MVP)
- deploy verification
- claims/adjusting
- change-management

Only `collect_evidence` tool bindings change.
