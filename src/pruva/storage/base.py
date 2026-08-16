from __future__ import annotations

from abc import ABC, abstractmethod

from pruva.models import Run


class RunStore(ABC):
    @abstractmethod
    def save(self, run: Run) -> Run: ...

    @abstractmethod
    def get(self, run_id: str) -> Run | None: ...

    @abstractmethod
    def list_runs(self) -> list[Run]: ...
