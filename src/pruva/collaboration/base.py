from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any

from pruva.models import AgentMessage, Run


class CollaborationBackend(ABC):
    """Who collaborates with whom. Settlement stays in Pruva."""

    name: str = "base"

    @abstractmethod
    def create_team(self, run: Run) -> dict[str, Any]: ...

    @abstractmethod
    def assign_task(self, run: Run, task_id: str, owner: str) -> AgentMessage: ...

    @abstractmethod
    def send_message(self, run: Run, message: AgentMessage) -> None: ...

    @abstractmethod
    def request_human_approval(self, run: Run, action_id: str, reason: str) -> dict[str, Any]: ...

    @abstractmethod
    def receive_result(self, run: Run, sender: str, payload: dict[str, Any]) -> None: ...

    @abstractmethod
    def publish_evidence(self, run: Run, evidence_id: str) -> dict[str, Any]: ...
