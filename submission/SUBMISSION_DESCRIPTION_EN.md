# Submission Description (EN, companion)

**Name:** Pruva — the settlement layer for AI agents

Enterprises can already let agents act. They cannot settle those acts. Chat logs, traces, and LLM self-scores are not settlement: conflicting workers are picked by fluency, failed tools still “complete,” and high-risk changes execute because a plan sounded right. More agents make unverified claims more dangerous.

Pruva adds Claim / Evidence / Settlement as infrastructure primitives on AgentTeams. A Manager-mapped Coordinator compiles a dependency-aware task graph. An Investigator may only collect evidence and file unsettled claims. An Executor may act only after a verdict, with a rollback plan for R2+. A Verifier runs a pyramid: schema and external state first, cross-source next, LLM-as-judge last. Conflicts are objects, not coin flips. R3+ requires a human. Shared state, evidence, and traces are structured; post-run memory cannot promote unmarked notes to facts.

The thesis is not “another ops bot.” It is settlement semantics AgentTeams does not provide. The same Skill registry serves ops, release, and claims—swap skill packs, not the runtime.

Status: mapping, identities, skill catalog, risk model, and a local incident-settlement MVP with conflict, failure replan, and approval block. Cloud products are adapters, not score padding.
