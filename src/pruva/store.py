from __future__ import annotations

from pruva.models import Run
from pruva.storage import default_store


def save(run: Run) -> Run:
    return default_store().save(run)


def get(run_id: str) -> Run | None:
    return default_store().get(run_id)


def list_runs() -> list[Run]:
    return default_store().list_runs()
