name: check_policy
version: 0.1.0
description: Risk and permission gate
purpose: Risk and permission gate
input_schema: {'required': ['risk']}
output_schema: {'required': ['allowed']}
invocation_conditions: when the owning agent needs this capability
required_permissions: R0
dependent_tools: []
failure_modes: [schema, permission, tool]
retry_policy: {max: 2}
fallback_behavior: fail closed and emit a span
security_boundary: declared permission only
verification_method: output schema + audit span
reusability: cross-industry via tool rebinding
used_by_agents: ['coordinator', 'executor']
audit_events: [pruva.skill.check_policy]
versioning_strategy: semver
