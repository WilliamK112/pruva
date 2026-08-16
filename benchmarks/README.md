# Benchmarks

Evaluation planned. **No fabricated success rates.**

## Cases (v0 design)

`cases.yaml` lists 12 incident/change fixtures. Metrics to collect after the runner exists:

- Task Success Rate
- Verified Success Rate (settled claims that remain true after probe)
- Tool Failure Recovery
- Wrong Action Rate
- Human Escalation Rate
- Latency
- Token Cost
- Retry Count

## Baselines

1. Single agent, no settlement
2. Naive multi-agent chat (no typed claims)
3. Pruva settlement loop

Do not publish numbers until `python -m benchmarks.run` has been executed on a frozen fixture set.
