from __future__ import annotations

from pruva.models import Run

_RUNS: dict[str, Run] = {}


def save(run: Run) -> Run:
    _RUNS[run.run_id] = run
    return run


def get(run_id: str) -> Run | None:
    return _RUNS.get(run_id)


def list_runs() -> list[Run]:
    return list(_RUNS.values())
