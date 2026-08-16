# Technical Feasibility

## Today (2026-08-16)

| Piece | Status |
| --- | --- |
| Typed run / claim / evidence / verdict | Implemented in MVP |
| 4 distinct agents | Implemented |
| Skill registry + permission + schema | Implemented |
| Verification pyramid (no LLM required) | Implemented |
| Conflict + replan + R3 block | Implemented |
| Trace + shared state + lesson memory | Implemented |
| AgentTeams live cluster | Designed (YAML + mapping); not required for prelims |
| Real MCP / Higress | Contract only |
| Benchmark numbers | Planned, not faked |

## Risks

| Risk | Mitigation |
| --- | --- |
| Judges see “ops demo” | Slide 1 is the primitive |
| LLM outage | `--deterministic` path |
| AgentTeams install too heavy for today | Local emulator + CRD sketches |
| Scope creep | One thesis: settlement |

## Semi-final plan

1. `agt apply` Team/Worker YAML
2. Put evidence files on MinIO
3. Show the same run objects in Element + Pruva console
4. Export spans toward AgentLoop
5. Add a second skill pack (change/release) to prove infra-ness
