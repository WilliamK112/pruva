from __future__ import annotations

import argparse
import json
import os
import sys
import webbrowser

import uvicorn

from pruva.collaboration import apply_status, validate_manifest
from pruva.registry import discover, load_registry
from pruva.runtime import execute_run
from pruva.store import save


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="pruva", description="The settlement layer for AI agents.")
    sub = parser.add_subparsers(dest="cmd", required=True)
    demo = sub.add_parser("demo", help="Run a settlement demo")
    demo.add_argument("--deterministic", action="store_true", default=True)
    demo.add_argument("--open", action="store_true")
    demo.add_argument("--port", type=int, default=8788)
    demo.add_argument("--json", action="store_true")
    demo.add_argument("--scenario", default="db_pool_exhausted")
    demo.add_argument("--collaboration", default="local")
    demo.add_argument("--github-owner", default="WilliamK112")
    demo.add_argument("--github-repo", default="pruva")
    demo.add_argument("--github-ref", default="main")
    sub.add_parser("serve", help="Start the API + console")
    skill = sub.add_parser("skill", help="Skill registry commands")
    skill_sub = skill.add_subparsers(dest="skill_cmd", required=True)
    skill_sub.add_parser("list")
    inspect = skill_sub.add_parser("inspect")
    inspect.add_argument("name")
    skill_sub.add_parser("validate")
    skill_sub.add_parser("doctor")
    at = sub.add_parser("agentteams", help="Validate or apply AgentTeams manifests")
    at.add_argument("action", choices=["validate", "apply-status"])
    args = parser.parse_args(argv)

    if args.cmd == "demo":
        github = None
        if args.scenario == "github_release":
            github = {"owner": args.github_owner, "repo": args.github_repo, "ref": args.github_ref}
        run = save(
            execute_run(
                _objective(args.scenario),
                args.scenario,
                collaboration=args.collaboration,
                github=github,
            )
        )
        if args.json:
            print(json.dumps(run.model_dump(), indent=2))
        else:
            _print_run(run)
        if args.open:
            webbrowser.open(f"http://127.0.0.1:{args.port}")
            uvicorn.run(
                "pruva.api:app",
                host=os.getenv("PRUVA_HOST", "127.0.0.1"),
                port=args.port,
                log_level="info",
            )
        return 0

    if args.cmd == "serve":
        uvicorn.run(
            "pruva.api:app",
            host=os.getenv("PRUVA_HOST", "127.0.0.1"),
            port=int(os.getenv("PRUVA_PORT", "8788")),
            reload=False,
        )
        return 0

    if args.cmd == "skill":
        return _skill(args)
    if args.cmd == "agentteams":
        report = validate_manifest() if args.action == "validate" else apply_status()
        print(json.dumps(report, indent=2))
        return 0 if report.get("ok") else 1
    return 1


def _objective(scenario: str) -> str:
    if scenario == "github_release":
        return "Verify whether the current main commit is safe to promote."
    return "Order service checkout p99 > 4s; customers report timeouts since 02:15 UTC"


def _skill(args) -> int:
    specs = load_registry()
    if args.skill_cmd == "list":
        for spec in specs.values():
            print(f"{spec.name:24} {spec.version} {spec.required_permissions.value} {','.join(spec.used_by)}")
        return 0
    if args.skill_cmd == "inspect":
        spec = discover(args.name)
        print(
            json.dumps(
                {
                    "name": spec.name,
                    "version": spec.version,
                    "description": spec.description,
                    "used_by": spec.used_by,
                    "required_permissions": spec.required_permissions.value,
                    "input_required": spec.input_required,
                    "output_required": spec.output_required,
                },
                indent=2,
            )
        )
        return 0
    if args.skill_cmd in {"validate", "doctor"}:
        errors = []
        from pruva.runtime import AGENTS

        impl_hints = {
            "collect_github_evidence",
            "verify_ci_status",
            "verify_release_claim",
            "collect_evidence",
            "bind_claim",
            "issue_verdict",
        }
        for spec in specs.values():
            if spec.used_by and not set(spec.used_by) & (set(AGENTS) | {"any"}):
                errors.append(f"{spec.name}: used_by {spec.used_by} not in known agents")
            if not spec.input_required or not spec.output_required:
                errors.append(f"{spec.name}: schema incomplete")
        print(json.dumps({"ok": not errors, "skills": len(specs), "errors": errors, "impl_hints": sorted(impl_hints)}, indent=2))
        return 0 if not errors else 1
    return 1


def _print_run(run) -> None:
    print(f"Pruva run {run.run_id}  status={run.status.value}  collab={run.collaboration}")
    print(f"objective: {run.objective}")
    print("agents:", ", ".join(run.agents))
    print("tasks:")
    for task in run.task_graph:
        print(f"  - {task.id:16} {task.owner:13} {task.status}")
    print("claims:")
    for claim in run.claims:
        print(f"  - [{claim.status.value}] ({claim.claim_type}) {claim.statement}")
    print("conflicts:")
    for conflict in run.conflicts:
        print(f"  - {conflict.reason} → {conflict.resolution[:80]}...")
    print("actions:")
    for action in run.actions:
        print(f"  - [{action.status}] {action.risk.value} {action.title}")
    print(f"replans={run.replan_count} traces={len(run.traces)} evidence={len(run.evidence)}")
    print("lesson:", run.lessons[0].statement if run.lessons else "none")


if __name__ == "__main__":
    sys.exit(main())
