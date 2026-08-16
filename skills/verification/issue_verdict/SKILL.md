name: issue_verdict
version: 0.1.0
description: Write a settlement verdict
purpose: Write a settlement verdict
input_schema: {'required': ['claim_id', 'status']}
output_schema: {'required': ['verdict_id']}
invocation_conditions: when the owning agent needs this capability
required_permissions: R0
dependent_tools: []
failure_modes: [schema, permission, tool]
retry_policy: {max: 2}
fallback_behavior: fail closed and emit a span
security_boundary: declared permission only
verification_method: output schema + audit span
reusability: cross-industry via tool rebinding
used_by_agents: ['verifier']
audit_events: [pruva.skill.issue_verdict]
versioning_strategy: semver
