# Judge Q&A + Red Team

## Judge A — Enterprise CTO: Why would I deploy this?

Because I cannot put AgentTeams into change management if a Worker sentence can page on-call and flip config. Pruva is the gate between “someone said it in a room” and “this is now an approved fact or action.” I keep AgentTeams for collaboration. I add settlement for liability.

## Judge B — Researcher: What is technically new?

Not “we added traces.” The typed object is **Settlement**: admissibility-graded evidence, conflict as a first-class record, verification pyramid with LLM last. Related work exists (RAILS, PoE, evidence-action drafts). Those are commerce protocols or papers. The combination — AgentTeams-native, skill-packaged, enterprise task loop, open runtime — is the contribution. We classify it as **emerging + novel combination**, not world-first.

## Judge C — OSS maintainer: What can others reuse?

- Claim / Evidence / Verdict JSON schemas
- Skill registry contract
- Tool contract that migrates to MCP without redesign
- Incident skill pack as an example, not the product
- Tests for state transitions, permission, retry, conflict

## Judge D — Security: What happens when the agent is wrong?

Fail closed. Verifier cannot execute. Unsettled ≠ fact. R3+ needs a human record. Rollback plan is required before R2 execute. Max two replans. Secrets never in git. MVP API is localhost-only.

## Judge E — VC: Why a company, not a feature?

Every agent platform will need a settlement API the way every storefront needed payments. Features (a checkbox in LangSmith, a Temporal activity) do not accumulate verdict history, skill-pack ecosystems, or auditor workflows. The moat is protocol + traces + skill network, not a prettier room.

## Red team (self-attack)

| Attack | Response |
| --- | --- |
| Fake multi-agent | Four distinct permissions; verifier has zero write tools |
| Unnecessary agents | Risk is a skill, not a fifth bot |
| LLM wrapper | Deterministic demo path; pyramid does not start with an LLM |
| No real skills | Registry + schemas + tests |
| No verification | Dedicated agent + pyramid |
| Bad AgentTeams mapping | Manager not in Team Room; table in docs |
| Fake novelty | Papers cited; class = novel combination |
| Too broad | One thesis: settlement |
| Demo-only | State machine + tests exist without UI |
| Non-reusable | Skills listed with multi-industry reuse |
| Cloud stuffing | USE / NO / LATER table in official requirements |

## Official rubric self-score (theoretical, materials + MVP design)

| Dimension | Score | Note |
| --- | --- | --- |
| Scenario value | 22 / 25 | Real incident; copyable via skill packs. Deduct 3 until a second vertical is shown. |
| Multi-agent loop | 23 / 25 | Four roles, conflict, replan, approval. Deduct 2 until live AgentTeams apply. |
| Skill engineering | 23 / 25 | Registry + contracts. Deduct 2 until version rollback is exercised in UI. |
| Eng + safety | 18 / 20 | Pyramid, R-levels, traces. Deduct 2: local unauthenticated API. |
| Open source | 4 / 5 | Apache-2.0 + docs. Deduct 1 until public GitHub + examples shine. |
| **Total** | **90 / 100** | Meets the ≥90 theoretical bar. Do not inflate after this. |
