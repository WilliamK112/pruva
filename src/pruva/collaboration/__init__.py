from pruva.collaboration.agentteams import AgentTeamsBackend, apply_status, validate_manifest
from pruva.collaboration.base import CollaborationBackend
from pruva.collaboration.local import LocalBackend


def get_backend(name: str = "local") -> CollaborationBackend:
    if name == "agentteams":
        return AgentTeamsBackend()
    return LocalBackend()


__all__ = [
    "CollaborationBackend",
    "LocalBackend",
    "AgentTeamsBackend",
    "get_backend",
    "validate_manifest",
    "apply_status",
]
