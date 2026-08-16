name: create_rollback_plan
version: 0.1.0
description: Attach before/after state and undo steps to an action
purpose: No R2+ action may execute without a reversible plan
input_schema: {required: [action_id]}
output_schema: {required: [rollback]}
invocation_conditions: After draft_remediation, before execute_action
required_permissions: R0
dependent_tools: []
failure_modes: [missing_before_state]
retry_policy: {max: 0}
fallback_behavior: block execute_action
security_boundary: no side effects
verification_method: rollback list non-empty for R2+
reusability: any effectful workflow
used_by_agents: [executor]
audit_events: [pruva.action.rollback_planned]
versioning_strategy: semver
