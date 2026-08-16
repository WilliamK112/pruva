# GOAI Status

TIME: 2026-08-16
CURRENT PHASE: feature/goai-hardening — first hardening pass landed
SUBMISSION READINESS: 95%
INFRA MATURITY: 68%

These two numbers are not the same.
Submission pack on main is still the prelim MVP.
This branch makes infrastructure claims demonstrable in code.

## DONE

- P0-1 AgentTeams adapter + official v1.2 `workerMembers` manifests (validated)
- P0-2 Dynamic task graphs (incident / github_release / financial_claim differ)
- P0-3 Read-only GitHub evidence tool + release skill pack
- P0-4 Benchmark runner with real numbers (see `benchmarks/results/`)
- P1 SQLite shared state + restart test
- P1 Generic verification rule registry + evidence grades
- P1 OpenTelemetry SDK spans (console export opt-in)
- P1 GitHub release vertical on the same runtime
- P2 GitHub Actions CI + skill CLI (`list|inspect|validate|doctor`)
- Human approve / reject / expire / multi-party
- Post-exec probe + rollback receipts

## IN PROGRESS

- Live `agt apply` once a cluster exists
- Plant-driven benchmark still small (n=12)

## BLOCKERS

- `agt` CLI not installed
- Docker daemon not running
- `kubectl` not found
- Live AgentTeams: Adapter implemented / Manifest validated / Live cluster execution pending environment

## NEXT THREE ACTIONS

1. Run `agt apply -f examples/agentteams/pruva-team.yaml` on a real cluster
2. OTLP export to Jaeger when compose is available
3. Grow the benchmark beyond 12 fixtures without inventing scores

## Notes

Do not delete `submission/`.
Do not treat 95% submission readiness as infra maturity.
