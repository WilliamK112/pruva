name: replan
version: 0.1.0
description: Rebuild remaining work after a verdict or conflict
purpose: Rebuild remaining work after a verdict or conflict
input_schema: {'required': ['reason']}
output_schema: {'required': ['replan_count']}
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
audit_events: [pruva.skill.replan]
versioning_strategy: semver
