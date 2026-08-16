# Tool Contract

MCP is recommended, not mandatory. MVP uses HTTP/in-process tools with a contract that can migrate to MCP by replacing the protocol adapter only.

## Common fields

Every tool implements:

```yaml
tool_name:
protocol: inprocess | http | mcp
endpoint:
authentication: none | consumer_token | future_higress
input_schema:
output_schema:
permission_scope: R0|R1|R2|R3|R4
timeout: 5s
retry_policy: {max: 2, backoff: exponential}
idempotency: key from (run_id, tool_name, canonical_input)
audit_logging: span + evidence pointer
fallback: return structured error, never silent empty success
migration_to_mcp: wrap the same input/output schemas as MCP tools
```

## Tools (incident pack)

| tool_name | protocol | endpoint | auth | scope | idempotent | MCP later |
| --- | --- | --- | --- | --- | --- | --- |
| mock_monitoring | inprocess | `tools.monitoring.query` | none | R0 | yes | `monitoring.query` |
| mock_logs | inprocess | `tools.logs.search` | none | R0 | yes | `logs.search` |
| mock_traces | inprocess | `tools.traces.get` | none | R0 | yes | `traces.get` |
| mock_config | inprocess | `tools.config.get/apply` | none | get R0 / apply R2 | apply needs idempotency key | Higress MCP |
| mock_ticket | inprocess | `tools.ticket.get` | none | R0 | yes | ITSM MCP |
| mock_probe | inprocess | `tools.probe.health` | none | R0 | yes | `probe.health` |
| mock_database | inprocess | `tools.db.slow_sql` | none | R0 | yes | DB MCP |

No tool holds cloud credentials. Future Higress consumer tokens stay on the gateway; Workers see only scoped tokens.

## Error model

```json
{"ok": false, "error_type": "timeout|denied|not_found|conflict", "retryable": true, "message": "..."}
```

Skills decide retry / fallback / escalate. Tools do not invent business claims.
