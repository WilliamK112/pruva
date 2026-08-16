# WINNER DECISION

**WINNER: Pruva**

Decision type: **D — Build new project**, extracting patterns from OpsPilot, multi-agent-openclaw, palinode, and vrp-ir. Do not submit those repos.

## Project Name

**Pruva**

Pronunciation: PROO-vah  
Length: 5 characters  
GitHub: `pruva`  
Feeling: infrastructure, proof, settlement  
Not occupied as an agent-infra product (unrelated AST/CVE repos exist)

**Tagline:** The settlement layer for AI agents.

## Category

Agent Infrastructure — Claim / Evidence / Settlement plane on AgentTeams.

## One-liner

Agents can act. Enterprises cannot trust actions they cannot settle. Pruva makes every agent output a claim that must clear evidence, conflict, risk, and verification before it becomes a decision.

## Problem

When 3, 30, or 30,000 agents work, the failure mode is not “the model is dumb.” It is:

- Workers emit fluent sentences that get treated as facts
- Two specialists disagree and a chat room picks a winner by vibe
- Tools fail and the system still “completes”
- High-risk actions execute because a planner sounded confident
- After the fact, nobody can answer *why this was allowed*

Logs and traces record calls. They do not settle claims.

## Why Now

- GOAI / AgentTeams makes multi-agent rooms the default collaboration fabric
- 2026 research (RAILS, PoE, evidence-action drafts, W3C auditability gap) names the missing layer but does not ship an AgentTeams-native runtime
- Enterprises will not scale agents that cannot produce replayable verdicts
- EU-style recordkeeping and change-management culture need artifacts, not screenshots of chats

## Target User

Platform / SRE / change-management / risk engineering teams who will run AgentTeams (or equivalent) and must let agents touch tickets, configs, deploys, or money-adjacent workflows.

Not: “people who want a smarter chatbot.”

## Existing Alternatives

| Alternative | Gap |
| --- | --- |
| AgentTeams rooms | Collaboration ≠ settlement |
| LangGraph / CrewAI | You hand-roll evidence and gates |
| LangSmith | Observability ≠ verdict |
| Temporal | Durable code, not LLM claim types |
| palinode / Lians | Memory, not action finality |
| RAILS / AEP | Commerce protocols, not ops/change runtime |

## Gap

No open runtime treats **Claim, Evidence, Conflict, Verdict, Approval, Rollback** as first-class objects sitting *on top of* AgentTeams, with Skills that any industry can reuse.

## Core Innovation / Thesis

**One thesis only:**

> Agents need settlement semantics. A claim is not a fact until it is settled.

Everything else (skills, traces, memory, approval) serves this thesis.

## Infrastructure Primitive

**Settlement** — analogous to a transaction commit, but for agent claims:

```
Claim + Evidence[] + Admissibility floor
    → Verification Pyramid
    → Verdict (settled | rejected | conflict | escalate)
    → Decision / Action / Rollback / Experience
```

## AgentTeams Fit

| Ours | AgentTeams |
| --- | --- |
| Coordinator | Manager |
| Incident Lead | Team Leader |
| Investigator / Executor | Workers |
| Verifier | Worker with verify-only permissions |
| Human approver | Human CR + Team Room |
| Evidence blobs | MinIO shared files |
| Structured messages | Room messages *plus* typed payloads |
| Skills | Worker.spec.skills / Manager skill delivery |

See `docs/AGENTTEAMS_MAPPING.md`.

## Skill Strategy

Skills are the reusable capability layer. Agents never call raw tools except through a Skill that declares schema, permission, retry, evidence output, and audit events. Registry: discover → authorize → validate in → invoke → validate out → trace.

## Context Strategy

MVP implements **three** of four official context types:

1. Shared State (run / task graph / claims / evidence / verdicts)
2. Trace / Observability (OTel-shaped spans)
3. Memory (run memory + long-term lessons; unmarked ≠ fact)

RAG is optional later (runbooks as files first).

## Security Strategy

- R0–R4 risk classes
- R3+ require human approval
- Workers never hold raw secrets (tool contract / future Higress)
- Verifier cannot execute effectful tools
- Rollback plan required before R2+ execute
- Secret-free repo; `.env.example` only

## Business Potential

The company is not “an ops bot.” It is the settlement plane every agent platform will need — the way Stripe is not “a website that charges cards” but a settlement API. Switching cost: verdict history, skill packs, policy tables, auditor workflows.

## Open-source Strategy

Apache-2.0. Runtime + schemas + Skill contract + incident skill pack. Cloud Skills / Nacos / Higress / AgentLoop are adapters, not the core.

## MVP

Runnable local loop:

1. Ingest incident
2. Build task graph
3. Investigator produces claims + evidence (including a planted conflict)
4. Executor proposes remediation
5. Verifier rejects one claim, detects conflict, forces replan
6. Risk gate blocks R3
7. Persist evidence, traces, post-run lesson

Works with or without an LLM (deterministic fixtures + optional model).

## Demo

90–180s: failure and conflict, not a green path. See `submission/DEMO_SCRIPT.md`.

## Competition Advantage

- Unmistakably Infra
- Honest novelty class
- Official AgentTeams mapping without tool-stuffing
- Skill engineering is real (registry + schemas)
- Demo shows the thing enterprises fear: agents being wrong

## Biggest Risk

Judges misread it as “another zero-ops demo.” Mitigation: first slide is the primitive; ops is only the first skill pack.

## Rejected alternatives (one line)

- Submit OpsPilot: high clone risk, weak thesis
- Submit Lians/palinode: fails 3-agent + AgentTeams gates
- Permission plane only: necessary feature, not the missing primitive
- Full agent transactions: not feasible today
