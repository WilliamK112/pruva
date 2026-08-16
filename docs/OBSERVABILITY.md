# Observability

MVP implements **Trace + Logs + lightweight Metrics** using the OpenTelemetry SDK
(`opentelemetry-api` / `opentelemetry-sdk`). Spans are created for run, skill, tool,
verification, and execution. Console export is opt-in via `PRUVA_OTEL_CONSOLE=1`.
OTLP / Jaeger is next, not faked.

## Span shape (OpenTelemetry GenAI-aligned)

We do not invent a closed schema. Fields follow common GenAI semantic conventions where they exist, plus settlement attributes.

| Field | Example |
| --- | --- |
| run_id | run_01 |
| task_id | tsk_rca |
| agent_id | agt_verifier |
| skill_id | cross_source_verify |
| tool_name | mock_logs |
| gen_ai.system / gen_ai.request.model | optional |
| input / output (redacted) | hashed if large |
| start_time / end_time | ISO-8601 |
| latency_ms | 12 |
| gen_ai.usage.input_tokens | 0 if deterministic |
| gen_ai.usage.output_tokens | 0 |
| estimated_cost_usd | 0.0 |
| status | ok / error |
| retry_count | 0 |
| confidence | 0.82 |
| verification_status | settled / rejected |
| error_type / error_message | timeout / … |
| human_approval | false |
| rollback | false |
| evidence_ids | ["ev_1"] |

## Metrics (counters)

- `pruva.claims.unsettled`
- `pruva.verdicts.rejected`
- `pruva.conflicts.opened`
- `pruva.actions.blocked_by_policy`
- `pruva.replan.count`

## Why AgentLoop / LoongSuite later

Same spans can be exported. We will not fake an AgentLoop integration in the initial submission.
