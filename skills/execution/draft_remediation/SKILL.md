name: draft_remediation
version: 0.1.0
description: Draft actions from settled claims
purpose: Draft actions from settled claims
input_schema: {'required': ['settled_claim_ids']}
output_schema: {'required': ['action_ids']}
invocation_conditions: when the owning agent needs this capability
required_permissions: R0
dependent_tools: []
failure_modes: [schema, permission, tool]
retry_policy: {max: 2}
fallback_behavior: fail closed and emit a span
security_boundary: declared permission only
verification_method: output schema + audit span
reusability: cross-industry via tool rebinding
used_by_agents: ['executor']
audit_events: [pruva.skill.draft_remediation]
versioning_strategy: semver
