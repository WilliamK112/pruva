# GitHub Release Verification Pack

Second vertical on the **same** settlement runtime. Not a second app.

Claim: `Commit {sha} passed required CI and is safe to promote.`

Graph (different from the incident graph):

```
inspect commit → inspect CI → inspect PR → file claim → verify → R3 promotion plan
```

Skills reused / added:

- `collect_github_evidence`
- `verify_ci_status`
- `verify_release_claim`
- shared: `bind_claim`, `issue_verdict`, `check_policy`

Executor does **not** production-deploy. Promotion is R3 → human approval.

Live GitHub: set `GITHUB_TOKEN` (read-only). Tests use fixtures.

```bash
pruva demo --scenario github_release
```
