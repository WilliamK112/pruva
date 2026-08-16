name: bind_claim
version: 0.1.0
description: Bind evidence and uncertainties into an unsettled claim
purpose: Bind evidence and uncertainties into an unsettled claim
input_schema: {'required': ['statement', 'evidence_ids']}
output_schema: {'required': ['claim_id']}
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
audit_events: [pruva.skill.bind_claim]
versioning_strategy: semver
