from __future__ import annotations

from pruva.models import Task


def validate_dependencies(tasks: list[Task]) -> None:
    ids = {t.id for t in tasks}
    for task in tasks:
        missing = [dep for dep in task.dependencies if dep not in ids]
        if missing:
            raise ValueError(f"{task.id} missing deps {missing}")


def ready(tasks: list[Task]) -> list[Task]:
    done = {t.id for t in tasks if t.status in {"done", "skipped"}}
    return [
        t
        for t in tasks
        if t.status == "pending" and all(dep in done for dep in t.dependencies)
    ]
