from __future__ import annotations

import shutil
import subprocess
from pathlib import Path
from typing import Any

import yaml

from pruva.collaboration.base import CollaborationBackend
from pruva.collaboration.local import LocalBackend
from pruva.models import AgentMessage, Run

ROOT = Path(__file__).resolve().parents[3]
DEFAULT_MANIFEST = ROOT / "examples" / "agentteams" / "pruva-team.yaml"
API_VERSION = "agentteams.io/v1beta1"
KINDS = {"Worker", "Team", "Human", "Manager"}


class ManifestError(ValueError):
    pass


def load_documents(path: Path) -> list[dict[str, Any]]:
    raw = path.read_text()
    docs = [d for d in yaml.safe_load_all(raw) if d]
    if not docs:
        raise ManifestError(f"no YAML documents in {path}")
    return docs


def validate_manifest(path: Path | None = None) -> dict[str, Any]:
    """Validate against AgentTeams v1.2 resource-management contract (not HiClaw inline workers)."""
    path = path or DEFAULT_MANIFEST
    docs = load_documents(path)
    errors: list[str] = []
    workers: set[str] = set()
    teams: list[dict[str, Any]] = []
    for i, doc in enumerate(docs):
        prefix = f"doc[{i}] {doc.get('kind')}"
        if doc.get("apiVersion") != API_VERSION:
            errors.append(f"{prefix}: apiVersion must be {API_VERSION}")
        kind = doc.get("kind")
        if kind not in KINDS:
            errors.append(f"{prefix}: unknown kind")
        name = (doc.get("metadata") or {}).get("name")
        spec = doc.get("spec") or {}
        if not name:
            errors.append(f"{prefix}: metadata.name required")
        if kind == "Worker":
            workers.add(name)
            if not spec.get("model"):
                errors.append(f"{prefix}: spec.model required")
        if kind == "Team":
            members = spec.get("workerMembers") or []
            if not members:
                errors.append(f"{prefix}: spec.workerMembers required (v1.2; spec.leader/workers is retired)")
            leaders = [m for m in members if m.get("role") == "team_leader"]
            if len(leaders) != 1:
                errors.append(f"{prefix}: exactly one workerMembers.role=team_leader")
            for member in members:
                if member.get("role") not in {"team_leader", "worker"}:
                    errors.append(f"{prefix}: role must be team_leader|worker")
            teams.append(spec)
        if kind == "Human":
            if "permissionLevel" not in spec:
                errors.append(f"{prefix}: spec.permissionLevel required")
            if not spec.get("displayName"):
                errors.append(f"{prefix}: spec.displayName required")
        if kind == "Manager" and not spec.get("model"):
            errors.append(f"{prefix}: spec.model required")
    for spec in teams:
        for member in spec.get("workerMembers") or []:
            ref = member.get("name")
            if ref not in workers:
                errors.append(f"Team references missing Worker {ref}")
    return {
        "ok": not errors,
        "path": str(path),
        "documents": len(docs),
        "errors": errors,
        "agt_available": bool(shutil.which("agt")),
        "docker_available": bool(shutil.which("docker")),
    }


def apply_status(path: Path | None = None) -> dict[str, Any]:
    """Attempt live apply only if agt exists. Never fake success."""
    report = validate_manifest(path)
    if not report["ok"]:
        return {**report, "applied": False, "reason": "manifest invalid"}
    agt = shutil.which("agt")
    if not agt:
        return {
            **report,
            "applied": False,
            "reason": "agt CLI not found; live cluster execution pending environment",
        }
    target = path or DEFAULT_MANIFEST
    try:
        proc = subprocess.run(
            [agt, "apply", "-f", str(target)],
            capture_output=True,
            text=True,
            check=False,
            timeout=60,
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        return {**report, "applied": False, "reason": str(exc)}
    return {
        **report,
        "applied": proc.returncode == 0,
        "returncode": proc.returncode,
        "stdout": proc.stdout[-4000:],
        "stderr": proc.stderr[-4000:],
    }


class AgentTeamsBackend(CollaborationBackend):
    """Maps Pruva roles onto AgentTeams Manager / Leader / Worker / Human.

    Live `agt apply` is attempted when the CLI exists. Otherwise messages stay
    typed on the Run (same payload that would be posted to a Team Room) and
    evidence is addressed as minio:// URIs.
    """

    name = "agentteams"

    def __init__(self, manifest: Path | None = None):
        self.manifest = manifest or DEFAULT_MANIFEST
        self._local = LocalBackend()
        self.last_apply: dict[str, Any] = {}

    def create_team(self, run: Run) -> dict[str, Any]:
        run.collaboration = self.name
        self.last_apply = apply_status(self.manifest)
        mapping = {
            "coordinator": "Manager",
            "leader": "Team Leader Worker (role=team_leader)",
            "investigator": "Worker",
            "verifier": "Worker",
            "executor": "Worker",
            "human": "Human permissionLevel=2",
        }
        team = {
            "backend": self.name,
            "manifest": str(self.manifest),
            "apply": self.last_apply,
            "mapping": mapping,
            "room": "Team Room excludes Manager (AgentTeams product rule)",
            "evidence_store": "minio://pruva-evidence",
        }
        self._local.create_team(run)
        run.collaboration = self.name
        return team

    def assign_task(self, run: Run, task_id: str, owner: str) -> AgentMessage:
        msg = self._local.assign_task(run, task_id, owner)
        msg.requested_action = "matrix_task_delegate"
        return msg

    def send_message(self, run: Run, message: AgentMessage) -> None:
        self._local.send_message(run, message)

    def request_human_approval(self, run: Run, action_id: str, reason: str) -> dict[str, Any]:
        payload = self._local.request_human_approval(run, action_id, reason)
        payload["channel"] = "element_team_room"
        payload["human"] = "oncall-l2"
        return payload

    def receive_result(self, run: Run, sender: str, payload: dict[str, Any]) -> None:
        self._local.receive_result(run, sender, payload)

    def publish_evidence(self, run: Run, evidence_id: str) -> dict[str, Any]:
        return {"uri": f"minio://pruva-evidence/{run.run_id}/{evidence_id}"}
