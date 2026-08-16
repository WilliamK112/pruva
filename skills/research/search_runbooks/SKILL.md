name: search_runbooks
version: 0.1.0
description: Search local runbook files
purpose: Search local runbook files
input_schema: {'required': ['query']}
output_schema: {'required': ['hits']}
invocation_conditions: when the owning agent needs this capability
required_permissions: R0
dependent_tools: []
failure_modes: [schema, permission, tool]
retry_policy: {max: 2}
fallback_behavior: fail closed and emit a span
security_boundary: declared permission only
verification_method: output schema + audit span
reusability: cross-industry via tool rebinding
used_by_agents: ['investigator']
audit_events: [pruva.skill.search_runbooks]
versioning_strategy: semver
