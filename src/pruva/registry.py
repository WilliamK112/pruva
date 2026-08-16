from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
from typing import Any, Callable

import yaml

from pruva.models import Risk

ROOT = Path(__file__).resolve().parents[2]
REGISTRY_PATH = ROOT / "skills" / "registry.yaml"

RISK_ORDER = {Risk.R0: 0, Risk.R1: 1, Risk.R2: 2, Risk.R3: 3, Risk.R4: 4}


@dataclass(frozen=True)
class SkillSpec:
    name: str
    version: str
    description: str
    used_by: list[str]
    required_permissions: Risk
    input_required: list[str]
    output_required: list[str]


class SkillError(Exception):
    pass


class PermissionDenied(SkillError):
    pass


class SchemaError(SkillError):
    pass


@lru_cache(maxsize=1)
def load_registry() -> dict[str, SkillSpec]:
    data = yaml.safe_load(REGISTRY_PATH.read_text())
    specs: dict[str, SkillSpec] = {}
    for item in data["skills"]:
        spec = SkillSpec(
            name=item["name"],
            version=item["version"],
            description=item["description"],
            used_by=item.get("used_by_agents", []),
            required_permissions=Risk(item["required_permissions"]),
            input_required=item.get("input_schema", {}).get("required", []),
            output_required=item.get("output_schema", {}).get("required", []),
        )
        specs[spec.name] = spec
    return specs


def discover(name: str) -> SkillSpec:
    specs = load_registry()
    if name not in specs:
        raise SkillError(f"unknown skill: {name}")
    return specs[name]


def check_permission(agent_scope: Risk, skill: SkillSpec) -> None:
    if RISK_ORDER[agent_scope] < RISK_ORDER[skill.required_permissions]:
        raise PermissionDenied(
            f"{skill.name} requires {skill.required_permissions}, agent has {agent_scope}"
        )


def check_schema(payload: dict[str, Any], required: list[str], label: str) -> None:
    missing = [key for key in required if key not in payload]
    if missing:
        raise SchemaError(f"{label} missing {missing}")


def doctor() -> dict[str, Any]:
    from pruva.runtime import AGENTS

    specs = load_registry()
    errors: list[str] = []
    for spec in specs.values():
        if spec.used_by and not set(spec.used_by) & (set(AGENTS) | {"any"}):
            errors.append(f"{spec.name}: used_by {spec.used_by} not in known agents")
        if not spec.input_required or not spec.output_required:
            errors.append(f"{spec.name}: schema incomplete")
        if not spec.version:
            errors.append(f"{spec.name}: missing version")
    return {"ok": not errors, "skills": len(specs), "errors": errors}


def invoke(
    name: str,
    agent_id: str,
    agent_scope: Risk,
    payload: dict[str, Any],
    fn: Callable[[dict[str, Any]], dict[str, Any]],
) -> dict[str, Any]:
    skill = discover(name)
    if skill.used_by and agent_id not in skill.used_by and "any" not in skill.used_by:
        raise PermissionDenied(f"{agent_id} may not invoke {name}")
    check_permission(agent_scope, skill)
    check_schema(payload, skill.input_required, "input")
    result = fn(payload)
    check_schema(result, skill.output_required, "output")
    result.setdefault("skill", name)
    result.setdefault("version", skill.version)
    return result
