name: execute_action
version: 0.1.0
description: Execute a gated action and write a receipt
purpose: Execute a gated action and write a receipt
input_schema: {'required': ['action_id']}
output_schema: {'required': ['status']}
invocation_conditions: when the owning agent needs this capability
required_permissions: R2
dependent_tools: []
failure_modes: [schema, permission, tool]
retry_policy: {max: 2}
fallback_behavior: fail closed and emit a span
security_boundary: declared permission only
verification_method: output schema + audit span
reusability: cross-industry via tool rebinding
used_by_agents: ['executor']
audit_events: [pruva.skill.execute_action]
versioning_strategy: semver
