name: capture_experience
version: 0.1.0
description: Write post-run lessons with epistemic status
purpose: Write post-run lessons with epistemic status
input_schema: {'required': ['statement']}
output_schema: {'required': ['lesson_id']}
invocation_conditions: when the owning agent needs this capability
required_permissions: R0
dependent_tools: []
failure_modes: [schema, permission, tool]
retry_policy: {max: 2}
fallback_behavior: fail closed and emit a span
security_boundary: declared permission only
verification_method: output schema + audit span
reusability: cross-industry via tool rebinding
used_by_agents: ['coordinator']
audit_events: [pruva.skill.capture_experience]
versioning_strategy: semver
