# Competitor Matrix

| System | Category | Multi-agent | Skills | Evidence as type | Deterministic verify | Conflict object | Approval/rollback | AgentTeams-native | Open runtime |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| AgentTeams | Collaboration OS | Yes | Yes | Files in MinIO, not typed claims | No | Room chat | Human in room | Itself | Yes |
| LangGraph | Orchestrator | Possible | Custom | State dict | You build it | You build it | You build it | No | Yes |
| AutoGen / CrewAI | Role agents | Yes | Thin | No | Rare | Chat | Rare | No | Yes |
| OpenAI Agents SDK | Runtime | Limited | Tools | No | Evals optional | No | Guardrails | No | Partial |
| Temporal | Workflow | Deterministic workers | Activities | History events | Yes for code | N/A | Compensations | No | Yes |
| LangSmith / Phoenix | Observability | Traces | N/A | Spans ≠ evidence | Eval jobs | No | No | No | Mixed |
| Letta / Mem0 / Zep / Lians | Memory | No | MCP | Memory items | Weak | Memory conflict optional | No | No | Yes |
| palinode | Audit memory | No | MCP | Epistemic + citations | Compaction executor | Contradict links | Git revert | No | Yes |
| RAILS paper | Commerce clearing | Protocol | N/A | Evidence Envelope | Admissibility model | Mesh | Settlement instructions | No | Spec |
| PoE paper | Execution certs | Runtime theory | N/A | ECES stream | Invariants | No | Deny=null effect | No | Prototype |
| GitHub Actions + policy | CI | Jobs | Actions | Artifacts | Tests | No | Approvals | No | Yes |
| **Pruva** | **Claim settlement plane** | **Yes, on AgentTeams** | **First-class registry** | **Claim + Evidence + Verdict** | **Pyramid: schema → state → cross-source → LLM last** | **First-class** | **R0–R4 + rollback plan** | **Mapped** | **Yes, Apache-2.0** |

## Positioning sentence

AgentTeams answers *how agents collaborate*.  
Observability answers *what calls occurred*.  
Memory answers *what was stored*.  
**Pruva answers whether a claim is settled enough to become an enterprise decision or an effectful action.**
