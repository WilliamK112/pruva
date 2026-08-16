# Pruva

**The settlement layer for AI agents.**

Today, agents can act, but they cannot reliably settle.  
We build Pruva. It gives every claim a verdict it can prove.

```
Enterprise task → AgentTeams rooms → Pruva settlement → tools / change / tickets
Claim + Evidence → Verification pyramid → Verdict → Action / Approval / Rollback
```

## Quickstart

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
pruva demo
pytest
pruva serve   # http://127.0.0.1:8788
```

Deterministic by default. No API key required.

## Why

Multi-agent rooms produce fluent sentences. Traces record calls. Memory stores more unmarked “facts.” None of that is **settlement**: a machine-checkable decision that a claim is admissible enough to become an enterprise fact or an effectful action.

Pruva is infrastructure, not an ops chatbot. The first demo is an incident because that loop is familiar. The product is the primitive.

## Architecture

See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md). Two planes:

- **Collaboration:** AgentTeams Manager / Team Leader / Workers / Human / Matrix / MinIO
- **Settlement:** Claim, Evidence, Conflict, Verdict, Policy (R0–R4), Skill registry

## Agents

| Agent | AgentTeams | Job |
| --- | --- | --- |
| Coordinator | Manager | Task graph, replan, experience |
| Investigator | Worker | Evidence + unsettled claims |
| Executor | Worker | Actions with rollback; no self-settle |
| Verifier | Worker | Pyramid; no write tools |

[docs/AGENT_IDENTITY.md](docs/AGENT_IDENTITY.md) · [docs/AGENTTEAMS_MAPPING.md](docs/AGENTTEAMS_MAPPING.md)

## Skills

First-class registry: discover → permission → schema → invoke → validate → trace.

Reusable across ops, release, and claims: `collect_evidence`, `cross_source_verify`, `issue_verdict`, `check_policy`, `create_rollback_plan`.

[docs/SKILL_CATALOG.md](docs/SKILL_CATALOG.md)

## Example

`pruva demo` plants a tool timeout, a conflicting stale ticket, a rejected claim, a settled config-change claim, an R2 revert with rollback, and an R3 index blocked on a human.

## Observability

OTel-shaped spans on every skill/tool call. Shared run state is the source of truth. Lessons cannot promote unmarked memory to facts.

## Security

R0–R4 gates. Verifier cannot execute. Secrets never committed. Local API only.

## Benchmark

[benchmarks/](benchmarks/) — evaluation planned. No invented percentages.

## Roadmap

- Prelim: this repo + PPT + 500-word brief
- Semi-final: `agt apply` AgentTeams YAML, Element room, MinIO evidence
- Later: Higress MCP adapter, Nacos skill publish, AgentLoop export, second vertical pack

## Open source

Apache-2.0. Cloud products are adapters, not the score function.

GOAI 新智基座（Agent Infra）2026 · submission pack in [`submission/`](submission/).
