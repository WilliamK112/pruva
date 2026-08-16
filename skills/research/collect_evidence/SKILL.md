name: collect_evidence
version: 0.1.0
description: Collect tool observations as evidence objects
purpose: Collect tool observations as evidence objects
input_schema: {'required': ['sources']}
output_schema: {'required': ['evidence_ids']}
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
audit_events: [pruva.skill.collect_evidence]
versioning_strategy: semver
