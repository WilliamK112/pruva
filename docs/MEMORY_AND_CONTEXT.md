# Memory and Context

Official requirement: implement at least **two** of Memory / RAG / Shared State / Trace. We implement **three**.

## 1. Shared State (primary)

The run object is the source of truth. Agents do not “remember in chat.” They read/write typed fields: objective, task graph, claims, evidence, conflicts, verdicts, risks, approvals.

## 2. Trace (primary)

Every skill/tool invoke is a span. See `docs/OBSERVABILITY.md`.

## 3. Memory (bounded)

| Layer | Lives | Write rule |
| --- | --- | --- |
| Working | current task | ephemeral, discarded at task close |
| Run | one run_id | all claims/evidence/verdicts |
| Long-term | lessons table | only via `capture_experience`; must have epistemic status |
| Organization knowledge | runbook files | human-curated; agents may cite, not silently overwrite |
| Execution experience | lesson.reuse = true | only if verifier settled and action verified |

### What may be written

- Settled claims with evidence ids
- Explicit failures and conflict resolutions
- Skill metadata hints (“mock_traces timed out twice”)

### What must not be written

- Secrets, tokens, PII dumps
- Unsettled guesses marked as facts
- Contradictory lessons without linking the conflict

### Expiry / contradiction

Lessons have `expires_at` and `status: fact | inference | open_question | unverified`. An unmarked memory is **unverified**, never a fact. (Idea credit: palinode’s epistemic stance; we do not copy their code.)

## 4. RAG (not in MVP)

Runbooks are ordinary files (`examples/runbooks/`). If retrieval quality becomes the bottleneck, add a Skill that searches a vector index. Not needed to prove settlement.
