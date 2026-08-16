from __future__ import annotations

from typing import Any

from pruva.collaboration.base import CollaborationBackend
from pruva.models import AgentMessage, Run


class LocalBackend(CollaborationBackend):
    """In-process rooms: typed messages on the Run object."""

    name = "local"

    def create_team(self, run: Run) -> dict[str, Any]:
        run.collaboration = self.name
        return {
            "backend": self.name,
            "team": "pruva-local",
            "members": list(run.agents),
            "room": f"local://runs/{run.run_id}",
        }

    def assign_task(self, run: Run, task_id: str, owner: str) -> AgentMessage:
        msg = AgentMessage(
            sender="coordinator",
            receiver=owner,
            task=task_id,
            requested_action="execute_task",
            confidence=1.0,
        )
        self.send_message(run, msg)
        return msg

    def send_message(self, run: Run, message: AgentMessage) -> None:
        run.messages.append(message)

    def request_human_approval(self, run: Run, action_id: str, reason: str) -> dict[str, Any]:
        payload = {"action_id": action_id, "reason": reason, "channel": "local"}
        run.risks.append(f"approval_requested:{action_id}")
        return payload

    def receive_result(self, run: Run, sender: str, payload: dict[str, Any]) -> None:
        run.messages.append(
            AgentMessage(
                sender=sender,
                receiver="coordinator",
                task=str(payload.get("task", "")),
                requested_action=str(payload.get("requested_action", "result")),
                confidence=float(payload.get("confidence", 0.0)),
            )
        )

    def publish_evidence(self, run: Run, evidence_id: str) -> dict[str, Any]:
        return {"uri": f"local://runs/{run.run_id}/evidence/{evidence_id}"}
