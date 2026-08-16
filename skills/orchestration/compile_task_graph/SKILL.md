name: compile_task_graph
version: 0.1.0
description: Compile a goal into a dependency-aware task graph
purpose: Compile a goal into a dependency-aware task graph
input_schema: {'required': ['objective']}
output_schema: {'required': ['tasks']}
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
audit_events: [pruva.skill.compile_task_graph]
versioning_strategy: semver
