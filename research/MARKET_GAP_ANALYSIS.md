# Market Gap Analysis

Question asked: if enterprises run 100 / 1,000 / 100,000 agents, which problems become **infrastructure**?

Timebox: 2026-08-16. Sources: official docs, GitHub, arXiv, IETF drafts, W3C CG issues. Not SEO blogs.

## 1. What exists (2026)

### Agent frameworks

| System | What it is | What it does not settle |
| --- | --- | --- |
| AgentTeams | Collaboration OS: Manager/Leader/Worker, Matrix rooms, Skills, MCP via Higress | Whether a Worker *claim* is true enough to become an enterprise decision |
| LangGraph | Graph-state orchestration | Evidence admissibility; cross-agent conflict as a typed object |
| AutoGen / AG2 | Conversation patterns | Production verification pyramid |
| CrewAI | Role crews | Deterministic verification + rollback |
| OpenAI Agents SDK | Tool-calling runtime | Multi-agent settlement + audit primitive |
| Google ADK | Google agent kit | Cross-framework evidence contract |
| AgentScope | Agent programming + Studio | Claim-level settlement |
| Semantic Kernel | Plugin/planner SDK | Enterprise action finality |
| OpenHands | Coding agent | General settlement plane |

### Memory

Letta, Mem0, Zep, Lians, palinode: store and retrieve. Palinode is closest (epistemic status + citations) but is **memory**, not **runtime settlement of actions**.

### Observability

LangSmith, Phoenix, AgentOps, Helicone, OpenTelemetry GenAI: traces of calls. A trace is not a verdict. Logs prove something happened inside one vendor; they do not make a claim independently re-checkable.

### Workflow infra

Temporal / Prefect / Dagster: durable workflows for deterministic workers. They do not understand LLM claims, evidence grades, or multi-agent conflict.

### Tooling

MCP connects tools. Skills.sh / Nacos distribute skills. Neither asks: *did the skill’s output actually support the claim?*

## 2. 2030 Test

| Pain | More agents → | Infra? |
| --- | --- | --- |
| Model quality | mixed; models improve | No |
| Prompt libraries | less severe | No |
| Agent identity / permission / secrets | more severe | Yes |
| Unverified claims entering ops/finance/change | **much more severe** | **Yes** |
| Conflicting agent conclusions | more severe | Yes |
| Irreversible wrong actions | more severe | Yes |
| Cost / routing | more severe | Yes |
| Memory pollution | more severe | Yes |
| Cross-framework lock-in | more severe | Yes |
| Skill version drift | more severe | Yes |
| Evidence provenance / audit / EU AI Act style recordkeeping | more severe | Yes |

Winner problem: **unsettled claims**. Every extra agent produces more statements that look like facts.

## 3. Infrastructure Test

A permission plane, a settlement plane, a skill registry, and a trace bus can serve pharma, finance, software, logistics, government, ecommerce. Only Skill packs and policy tables change.

A “pharma literature agent” cannot. That is an application.

## 4. Primitive Test

Software already has: Process, File, Transaction, Identity, Permission, Version.

Agent era still missing a **widely implemented runtime primitive**:

> **Settlement**: a claim cannot become a decision until evidence meets an admissibility floor, conflicts are resolved, risk is gated, and the verdict is append-only.

Nearby research (do **not** claim first-in-world):

| Work | Class | Gap vs Pruva |
| --- | --- | --- |
| RAILS (arXiv:2606.08790) | Agentic *commerce* clearing | Payments/obligations, not AgentTeams enterprise task runtime |
| IETF draft-msebenzi-evidence-action-00 | Signed action evidence family | Protocol draft, no multi-agent skill runtime |
| AEP (A-Comm evidence protocol) | Commerce dispute bundles | Wraps checkout/payment, not ops/change loops |
| W3C AI Agent Protocol #34 | Auditability gap statement | Problem statement, not implementation |
| Proof of Execution (arXiv:2607.05397) | Runtime PoE certificates | Single execution integrity, not claim conflict settlement |
| Matrix provenance layer (arXiv:2608.12761) | Governed workflow provenance | Research layer; not AgentTeams + Skill registry |
| Evidence tracing survey (arXiv:2606.04990) | Taxonomy | Survey, not product |
| ProofRail / Zenodo grammar | Institutional reliance grammar | Architecture essay |

**Novelty class: Emerging problem + Novel combination.**

Not “nobody has thought about evidence.”  
Yes “no open, AgentTeams-native, skill-packaged **claim settlement runtime** for enterprise task loops, with a verification pyramid that refuses to let LLM-as-judge be the first gate.”

## 5. Market blank we will occupy

Enterprises will deploy AgentTeams-like rooms. They will still ask:

1. Which sentences are claims?
2. What evidence is admissible?
3. What happens when two workers disagree?
4. Which actions may execute?
5. Can we replay why we approved?

Pruva is the plane that answers those questions **between** AgentTeams collaboration and enterprise systems.

```
Enterprise Task
    → AgentTeams (who talks to whom)
    → Pruva Settlement (what may become true / what may execute)
    → Tools / MCP / change / tickets
```

## 6. What we will not build

- Another chat orchestrator
- A memory product competing with Lians/Mem0
- A full K8s control plane
- A commerce clearinghouse clone of RAILS
- A dashboard-only observability skin
