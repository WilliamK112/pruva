name: cross_source_verify
version: 0.1.0
description: Compare two independent evidence sources before a claim may settle
purpose: Prevent fluency or a single ticket note from becoming a fact
input_schema:
  required: [claim_id]
output_schema:
  required: [ok]
invocation_conditions: After schema validation, before issue_verdict
required_permissions: R0
dependent_tools: [mock_config, mock_ticket, mock_logs]
failure_modes: [missing_source, contradiction, timeout]
retry_policy: {max: 0}
fallback_behavior: fail closed (ok=false)
security_boundary: read-only
verification_method: digest + field compare
reusability: any domain with two independent sources
used_by_agents: [verifier]
audit_events: [pruva.verify.cross_source]
versioning_strategy: semver; pin on Worker.spec.skills
