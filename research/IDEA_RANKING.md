# Idea Ranking

Weights:

| Dimension | Weight |
| --- | --- |
| GOAI official track fit | 15 |
| Official rubric potential | 15 |
| Future market demand | 15 |
| Novelty | 12 |
| Infra-ness | 10 |
| Technical moat | 8 |
| Demo wow | 8 |
| Feasibility (today) | 7 |
| Open-source potential | 5 |
| Existing asset leverage | 5 |

Scores are 0–weight. Total /100.

## 15+ candidates

### Safe / practical

| ID | Idea | Total | Notes |
| --- | --- | --- | --- |
| S1 | Zero-ops multi-agent (OpsPilot-like) | 71 | Official scenario; low novelty; many clones |
| S2 | Agent permission + approval plane | 74 | Strong safety; weaker “new primitive” story |
| S3 | Versioned Skill registry | 70 | Necessary but looks like Nacos-lite |
| S4 | Shared state + OTel traces | 68 | Hygiene, not a company |
| S5 | Software change verify loop | 73 | Good demo; still an app unless settlement is core |

### Ambitious

| ID | Idea | Total | Notes |
| --- | --- | --- | --- |
| A1 | Agent transaction / compensation layer | 80 | Temporal-for-agents; hard in one day |
| A2 | Memory lifecycle (write/forget/conflict) | 72 | Crowded (Letta/palinode) |
| A3 | Trust graph from run history | 69 | Needs data moat we do not have |
| A4 | Agent / Skill discovery DNS | 64 | Premature without a network |
| A5 | Cross-framework interoperability bus | 66 | Too broad for today |

### Highly novel

| ID | Idea | Total | Notes |
| --- | --- | --- | --- |
| N1 | **Claim Settlement runtime (Pruva)** | **88** | Missing primitive; maps AgentTeams; demo = conflict+fail+recover |
| N2 | Agent Execution Git (branch/replay actions) | 77 | Beautiful; 1-day MVP too thin |
| N3 | Context compiler (minimal high-value context) | 71 | Research-y; hard to show in 2 minutes |
| N4 | Admissibility grades as runtime types | 82 | Subsumed by N1 |
| N5 | Agent SLA / cost metering plane | 63 | Infra but weak GOAI story |
| N6 | First-class conflict protocol | 79 | Feature of N1, not standalone |
| N7 | Experience → Skill metadata evolution | 70 | Post-run loop; supporting feature |
| N8 | Verification pyramid as infra (LLM last) | 81 | Feature of N1 |

## Detailed scores (finalists)

| Dim | N1 Pruva | A1 Txn | N4 Admissibility | S2 Permission | S1 OpsPilot |
| --- | --- | --- | --- | --- | --- |
| GOAI fit /15 | 14 | 12 | 13 | 12 | 13 |
| Rubric /15 | 14 | 12 | 13 | 12 | 11 |
| Demand /15 | 14 | 13 | 13 | 13 | 11 |
| Novelty /12 | 10 | 9 | 10 | 6 | 3 |
| Infra /10 | 10 | 10 | 9 | 9 | 5 |
| Moat /8 | 6 | 6 | 6 | 5 | 2 |
| Demo /8 | 8 | 6 | 6 | 5 | 7 |
| Feasibility /7 | 6 | 3 | 5 | 6 | 7 |
| OSS /5 | 4 | 4 | 4 | 3 | 3 |
| Assets /5 | 2 | 2 | 2 | 3 | 5 |
| **Total** | **88** | **77** | **81** | **74** | **67** |

N4 and N8 fold into N1. A1 becomes a later skill (`CompensateAction`) on the same runtime.

## Competition rubric simulator (finalists)

Official: Scenario 25 / Multi-agent 25 / Skill 25 / Eng+Safety 20 / OSS 5.

| Candidate | Scenario | Multi-agent | Skill | Eng+Safety | OSS | Competition | Market |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **N1 Pruva** | 22 | 23 | 23 | 18 | 4 | **90** | 88 |
| N4 only | 18 | 20 | 20 | 16 | 4 | 78 | 81 |
| A1 Txn | 19 | 21 | 18 | 15 | 4 | 77 | 77 |
| S2 Permission | 18 | 20 | 19 | 18 | 3 | 78 | 74 |
| S1 OpsPilot as-is | 20 | 21 | 18 | 14 | 3 | 76 | 67 |

Pruva wins both scoreboards. OpsPilot as-is is a strong *demo skin*, a weak *thesis*.

## Novelty verification (N1)

Search: GitHub, Google, arXiv, IETF, W3C CG, major frameworks (2026-08-16).

- Already solved: chat orchestration, tool calling, traces, memory stores
- Partially solved: provenance papers, commerce clearing specs, audit memory
- Emerging: evidentiary provenance as a required layer
- Open problem: production settlement of multi-agent *enterprise task claims*
- **Novel combination**: AgentTeams mapping + typed Claim/Evidence/Verdict + verification pyramid + Skill registry + incident demo
- Potential new primitive: **Settlement** (not “another agent”)

We will never say “全球首创”. We will say “missing runtime primitive, emerging research, no AgentTeams-native open implementation for enterprise task loops.”
