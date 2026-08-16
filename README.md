# Pruva

**The settlement layer for AI agents.**

Agent output is a claim.  
**A claim is not a fact until settlement.**

```
AgentTeams (who collaborates)
        │
        ▼
     Claims
        │
        ▼
      Pruva
        │
        ▼
     Evidence → Verification → Verdict → Policy → Action
        │
        └── post-verify / rollback / audit
```

## Quickstart

```bash
python3.11 -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
pruva demo
pruva demo --scenario github_release
pruva agentteams validate
pytest -q
pruva serve   # http://127.0.0.1:8788
```

Demo A is deterministic (timeout, conflict, R3 block).  
Demo B uses GitHub evidence (fixture in tests; live API when `GITHUB_TOKEN` is set).

## Why this is not Feishu / LangGraph / traces

Collaboration suites execute work in a product. Observability records calls. Pruva **settles** whether a claim may become an enterprise decision.

## Architecture

Settlement runtime + collaboration interface (`local` | `agentteams`).  
AgentTeams live `agt apply` is attempted only when the CLI exists. This machine: adapter + validated v1.2 manifests; cluster pending.

See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) and [docs/AGENTTEAMS_MAPPING.md](docs/AGENTTEAMS_MAPPING.md).

## Agents / Skills / Security / Benchmark

Four permission-isolated agents. Skill registry is reusable across incident and GitHub-release packs. R0–R4 gates. Benchmarks: `python -m benchmarks.run` — real numbers, no invented percentages.

Apache-2.0. GOAI 新智基座 2026.
