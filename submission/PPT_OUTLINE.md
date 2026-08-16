# PPT Outline (12 slides)

Rule: one idea per slide. Prefer diagram / metric / flow / comparison. No walls of text.

## Slide 1 — Project

**Pruva**  
The settlement layer for AI agents.

Today, agents can act, but they cannot reliably settle.  
We build Pruva. It gives agents a verdict they can prove.

GOAI · 新智基座 Agent Infra · 2026

## Slide 2 — The Problem

Enterprise task → many agents → fluent answers → **unsettled claims enter production**.

Three failures:

1. Conflict resolved by tone
2. Tool failure still marked done
3. High-risk action without a receipt

2030: more agents → worse.

## Slide 3 — Why current agents fail

| What teams buy | What they get |
| --- | --- |
| Multi-agent chat | A longer transcript |
| Traces | Calls, not verdicts |
| Memory | More unmarked “facts” |
| Skills as prompts | One-off scripts |

Missing primitive: **Settlement**.

## Slide 4 — Our infrastructure primitive

```
Claim + Evidence + Admissibility floor
        → Verification Pyramid
        → Verdict
        → Decision / Action / Rollback
```

A claim is not a fact until it is settled.

## Slide 5 — Architecture

Client → API → AgentTeams rooms  
Coordinator → Task Graph → Investigator / Executor / Verifier  
Skill Registry → Tool/MCP contract  
Shared State · Evidence · Policy · Trace

Two planes: **Collaboration** (AgentTeams) + **Settlement** (Pruva).

## Slide 6 — AgentTeams workflow

Manager = Coordinator  
Team Leader = incident lead  
Workers = Investigator, Executor, Verifier  
Human = R3+  
MinIO = evidence blobs  
Room message = projection of a typed payload

Table from `docs/AGENTTEAMS_MAPPING.md` (compact).

## Slide 7 — Skill engineering

Registry path: discover → authz → schema → invoke → validate → trace.

Reusable: `collect_evidence`, `cross_source_verify`, `issue_verdict`, `check_policy`, `create_rollback_plan`.

Same skills; different industry packs.

## Slide 8 — Context + verification + observability

Three of four official context types: Shared State, Trace, Memory.  
Pyramid: Deterministic → External state → Cross-agent → LLM last → Human.  
OTel-shaped spans: run/task/agent/skill/tool/verdict/cost.

## Slide 9 — Failure / approval / rollback

R0 auto · R1 audit · R2 rollback-required · R3 human · R4 multi-party.  
Demo plants: timeout, conflicting evidence, verification reject, R3 block.  
Recovery: detect → replan → alternate path → settle.

## Slide 10 — Demo

Incident: connection pool collapse.  
Graph appears. Claims filed. Conflict opens. One claim rejected.  
Low-risk cache warm executes with receipt. Index build waits for approval.  
Timeline shows evidence ids, not a chat dump.

## Slide 11 — Landscape

AgentTeams = who talks.  
LangSmith = what was called.  
Temporal = durable code.  
RAILS/PoE = papers/protocols.  
**Pruva = whether a claim may become a decision.**

Honest: emerging problem, novel combination — not “world first.”

## Slide 12 — Open source + roadmap

Apache-2.0 · schemas · skill contract · incident pack.  
Now: local MVP.  
Semi-final: AgentTeams YAML apply + Element room.  
Later: Higress MCP, Nacos skills, AgentLoop export.

Repo: github.com/WilliamK112/pruva *(create after local freeze)*
