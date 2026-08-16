name: resolve_conflict
version: 0.1.0
description: Resolve a conflict by evidence comparison
purpose: Resolve a conflict by evidence comparison
input_schema: {'required': ['conflict_id']}
output_schema: {'required': ['resolution']}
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
audit_events: [pruva.skill.resolve_conflict]
versioning_strategy: semver
