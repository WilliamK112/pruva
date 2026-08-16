# Preliminary benchmark

Preliminary internal benchmark. 12 deterministic fixtures. Not statistically conclusive. Token/cost N/A in deterministic mode. Pruva task-success is lower than naive multi-agent because it refuses unsettled claims and R3 actions; naive still reports success.

Pruva task-success can be lower than naive multi-agent: naive still counts
unsettled fluent actions as success. Token/cost is N/A in deterministic mode.

Cases: 12

| System | Task success | Verified success | Conflict detect | Wrong action | Tool recovery | Escalation | Avg retries | Avg latency |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| single | 66.7% | 0.0% | 0.0% | 33.3% | 0.0% | 0.0% | 0.0 | 0.0ms |
| naive_multi | 100.0% | 83.3% | 0.0% | 16.7% | 100.0% | 0.0% | 1.0 | 0.0ms |
| pruva | 66.7% | 83.3% | 16.7% | 0.0% | 100.0% | 100.0% | 0.33 | 0.1ms |
