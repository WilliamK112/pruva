name: validate_schema
version: 0.1.0
description: Deterministic claim/evidence schema checks
purpose: Deterministic claim/evidence schema checks
input_schema: {'required': ['claim_id']}
output_schema: {'required': ['ok']}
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
audit_events: [pruva.skill.validate_schema]
versioning_strategy: semver
