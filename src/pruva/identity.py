"""Per-agent tool credentials. Merging the four agents into one function would drop these gates."""

from __future__ import annotations

from pruva.registry import PermissionDenied

AGENT_TOOLS: dict[str, frozenset[str]] = {
    "coordinator": frozenset(),
    "investigator": frozenset(
        {
            "mock_monitoring",
            "mock_logs",
            "mock_traces",
            "mock_config",
            "mock_ticket",
            "github_repo",
            "github_commit",
            "github_workflow",
            "github_pr",
            "github_files",
        }
    ),
    "verifier": frozenset({"mock_probe"}),
    "executor": frozenset({"mock_config.apply", "mock_probe"}),
}


class CredentialDenied(PermissionDenied):
    pass


def allow_tool(agent_id: str, tool: str) -> None:
    allowed = AGENT_TOOLS.get(agent_id)
    if allowed is None:
        raise CredentialDenied(f"unknown agent {agent_id}")
    if tool not in allowed:
        raise CredentialDenied(f"{agent_id} has no credential for {tool}")
