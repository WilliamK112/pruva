# Demo Script (90–180 seconds)

Do **not** show a green path.

## Setup (before recording)

```bash
cd /Users/William/Projects/pruva
python3 -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
pruva demo --open
```

## Voiceover

**0:00 Task**  
“Order service is timing out. Two alerts and a customer ticket. This is an enterprise incident, not a chat question.”

**0:15 Graph**  
Show task graph: intake → investigate → verify → remediate → verify-again.  
Four agents with different permissions.

**0:30 Skills + tools**  
Investigator calls `collect_evidence` → monitoring, logs, config.  
One tool **times out** on traces. Skill retries once, then records `error_type=timeout` and continues with partial evidence.

**0:50 Shared context**  
Open the run JSON: claims, evidence hashes, uncertainties.  
Not a blob of chat.

**1:05 Conflict**  
Two claims: “pool size was changed to 8” vs “no config change in 24h.”  
System opens a **Conflict** object. It does not pick the fluent one.

**1:20 Verification**  
Verifier: schema pass, then `cross_source_verify`.  
Config snapshot contradicts the “no change” claim → **rejected**.  
Change claim **settled** with two evidence ids.

**1:35 Recovery**  
Coordinator `replan`s. Executor proposes: revert pool (R2) + add index (R3).  
R2 has before/after + rollback. R3 **blocked** waiting for human.

**1:50 Evidence / trace**  
Timeline: spans with skill_id, latency, verification_status, evidence_ids.  
Post-run lesson written as `inference`, not `fact`.

**2:00 Close**  
“Agents acted. Only settled claims became decisions. That is the infrastructure.”

## Failure plants (must appear)

| Plant | What the UI shows |
| --- | --- |
| Tool timeout | retry_count=1, fallback evidence |
| Conflicting evidence | conflicts[] length ≥ 1 |
| Verification failure | verdict=rejected |
| Permission / risk | R3 action status=awaiting_approval |

## If live LLM is down

Run `pruva demo --deterministic`. Same objects. Say so aloud — it is a feature.
