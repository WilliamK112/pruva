# Existing Project Audit

Scope: https://github.com/WilliamK112 (gh auth as WilliamK112) + local `~/Projects`, `~/Documents`, `~/dashboard_project`, `~/deer-flow`, `~/palinode`.

Do not delete or overwrite originals. Scores are 0–100 GOAI Agent Infra fit.

## Summary Decision

No existing repo should be submitted as-is.

Highest leverage assets:

1. `~/Projects/agentteams-guangzhou-lab/opspilot-zero-demo` — already AgentTeams-shaped zero-ops demo
2. `~/Projects/multi-agent-openclaw` — planner / executor / QA + skill logs + approval
3. GitHub `palinode` / `Lians` — memory + epistemic claims
4. GitHub `vrp-ir` — source-traceable audit reports
5. GitHub `mcp-security-scanner` — tool permission scanning

Extract patterns. Build a new infra repo.

## Table

| Project | Current Function | Infra Components | Reusable Code | Weakness | GOAI Fit | Rewrite Cost | Potential | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| opspilot-zero-demo (local) | 4-agent zero-ops AgentTeams demo + mock tool gateway | Agent identity, skills md, risk levels, recovery verify, MCP mapping notes | Skill docs, mock tools, scenario JSON, AgentTeams runbook | App not primitive; official reference scenario; many teams will clone this shape | High as **demo vertical**, low as thesis | Med | Extract scenario + risk model | 78 |
| multi-agent-openclaw (local) | Node planner→executor→QA CLI/API | Role split, skill logs, approval gate, multi-provider LLM | Orchestrator, skill allowlist, run export / judge JSON | Writing-workflow app; not AgentTeams; skills are thin wrappers | Med | High to remap | Reuse judge/revision + structured run export | 61 |
| Lians (GitHub, fork) | Local-first agent memory MCP | Memory MCP, SQLite, SDKs | Memory API patterns | Memory product, not multi-agent infra; upstream is Lians-ai | Low as submission, med as context layer | High (IP/upstream) | Optional memory backend later | 44 |
| palinode (GitHub, fork) | Audit-grade file-native memory | Epistemic status, evidence links, git versioned memory | Claim/evidence mental model | Upstream phasespace-labs; memory not settlement runtime | Med conceptually | High if forked | Steal the *idea*: unmarked ≠ fact | 58 |
| apm (GitHub, fork) | Microsoft Agent Package Manager | Skill/plugin manifest | Manifest shape | Not our code; package manager ≠ runtime | Low | N/A | Registry inspiration | 36 |
| mcp-security-scanner | Scan MCP tools for dangerous perms | Permission heuristics | Risk taxonomy | Scanner, not closed-loop agents | Low–med | Med | Feed Risk Gate skill | 40 |
| vrp-ir | Config → IR → line-cited audit report | Evidence binding, citations | Audit report pattern | Network-security vertical | Med conceptually | High | Evidence citation style | 47 |
| akang-health-industry-os | Health industry web OS | Enterprise domain objects | Scenario language | App shell, little agent infra | Low as infra | High | Optional later vertical | 28 |
| akang-ai-training | PPT training decks | None | None | Not a system | 0 | N/A | Domain storytelling only | 8 |
| openclaw (GitHub fork) | Personal assistant runtime | Worker runtime familiarity | None safely (upstream) | Framework, not our infra | Low | N/A | AgentTeams Worker runtime literacy | 22 |
| NeMo-Agent-Toolkit (fork) | NVIDIA agent toolkit | Team connect patterns | None | Upstream | Low | N/A | Competitor literacy | 15 |
| kinaxis-mcp-server | Domain MCP | MCP server shape | Contract style | Vertical connector | Low | Low | TOOL_CONTRACT example | 25 |
| mcp-toolbox-sdk-python | MCP DB toolbox SDK | MCP client | None | Upstream | Low | N/A | — | 12 |
| spec-kitty | Spec-driven coding | Task graphs, worktrees | Planning UX | Dev-tool app | Low–med | High | Task graph inspiration | 33 |
| copilot-lens | Local chat memory browser | Memory search | None | Client memory UI | Low | N/A | — | 18 |
| personal-ai | Local assistant + MCP | Plugins, memory | Little | App | Low | High | — | 20 |
| trustpoint | Machine identity trust anchor | Identity / PKI | Conceptual | Not agent runtime | Low | High | Agent identity later | 24 |
| FabricOps | K8s operator for Fabric | Declarative reconcile | Operator mindset | Blockchain | Low | N/A | CRD thinking like AgentTeams | 19 |
| freshdata | DataFrame cleaning | Deterministic validation | Validators | Data prep lib | Low | Low | Deterministic verify skill | 21 |
| ctm-adaptive-thinking-benchmark | Adaptive compute benchmark | Eval harness idea | Metrics thinking | Research bench | Low | Med | Benchmark skeleton | 23 |
| deer-flow (local) | ByteDance multi-agent research | LangGraph-like flow | None (upstream) | Research app | Low | N/A | Competitor | 16 |
| react-dashboard | Video download dashboard | Job monitor UI | Progress UI patterns | Unrelated domain | Low | Med | Dashboard widgets | 14 |
| skills (GitHub) | TS skills repo | Skill packaging | Unknown / thin | Not a runtime | Low | Med | Catalog format | 20 |
| alphafold-sovereign-mcp | Bio MCP + KG | MCP + evidence sources | Multi-source compose | Vertical | Low | High | Cross-source verify analog | 26 |
| secure-ai-tooling | CoSAI risk map | Risk language | Taxonomy | Framework doc | Low | Low | Risk levels | 22 |
| agentteams-guangzhou-lab root | Lab wrapper | hello_world + opspilot | See opspilot | Empty otherwise | — | — | — | 10 |

## GitHub org notes

WilliamK112 contains many **forks** (openclaw, Lians, palinode, apm, NeMo, twenty, lexical, docs). Forks are literacy, not contest IP. Do not submit a fork. Do not copy upstream code into Pruva.

Original / more owned signal: `vrp-ir`, `mcp-security-scanner`, `freshdata`, `akang-health-industry-os`, `mdpipe`, `globalai-ad-studio`, local `opspilot-zero-demo`, local `multi-agent-openclaw`.

## BUILD / PIVOT / REUSE

| Option | Verdict |
| --- | --- |
| A Submit existing as-is | **No.** OpsPilot is the closest but is a reference-shaped ops app. Lians/palinode fail Agent count + AgentTeams + Skill engineering. |
| B Extract infra from existing | **Partial yes.** Extract: OpsPilot scenario + risk levels; OpenClaw judge loop; palinode “unmarked ≠ fact”; vrp-ir citations. |
| C Major pivot of OpsPilot | Possible but pollutes an existing lab repo and still looks like “ops agent”. |
| D Build new project | **YES.** New thesis, clean license, maps AgentTeams without pretending OpsPilot was always a settlement plane. |

**Decision: D + B extraction. Winner = Pruva.**
