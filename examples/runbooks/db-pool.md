# Runbook: DB pool exhaustion

1. Confirm `db.pool.maxSize` current vs previous.
2. Correlate pool timeout logs and checkout traces.
3. Prefer config snapshot over a single ticket comment.
4. Revert pool size (R2) only with a rollback plan.
5. Schema/index changes are R3 — wait for a human.
