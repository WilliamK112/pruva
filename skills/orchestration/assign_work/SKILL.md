name: assign_work
version: 0.1.0
description: Bind tasks to agents and required skills
purpose: Bind tasks to agents and required skills
input_schema: {'required': ['tasks']}
output_schema: {'required': ['assignments']}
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
audit_events: [pruva.skill.assign_work]
versioning_strategy: semver
