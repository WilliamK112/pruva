# Security

## Risk levels

| Level | Meaning | Default gate |
| --- | --- | --- |
| R0 | Read-only | auto |
| R1 | Reversible write | auto + audit |
| R2 | External side effect | policy (MVP: audit + rollback plan required) |
| R3 | Financial / security / destructive | human approval |
| R4 | Critical / multi-system | multi-party approval (MVP: block + escalate) |

## Permission model

- Each Agent has `permission_scope`
- Each Skill declares `required_permissions`
- Each Tool declares `permission_scope`
- Registry denies invoke if agent scope < skill or tool scope
- Verifier has **no** effectful tools

## Secrets

- Never commit API keys, tokens, cookies, private configs
- `.env.example` lists names only
- `.gitignore` includes `.env`, `*.pem`, credential dumps
- Future: Higress holds real keys; Workers get consumer tokens

## When the agent is wrong

1. Verifier fail-closed
2. Conflict object, not silent pick
3. Max 2 replans
4. R3+ cannot execute without approval record
5. Rollback plan exists before R2+ execute
6. Audit span remains even if the run is rejected

## Threat notes (honest)

MVP is local and unauthenticated. Do not expose the API to a network. Semi-final: bind to localhost, add Human SSO via AgentTeams, add Higress.
