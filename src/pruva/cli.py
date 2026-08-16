from __future__ import annotations

import argparse
import json
import os
import sys
import webbrowser

import uvicorn

from pruva.runtime import execute_run
from pruva.store import save


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="pruva", description="The settlement layer for AI agents.")
    sub = parser.add_subparsers(dest="cmd", required=True)
    demo = sub.add_parser("demo", help="Run the incident settlement demo")
    demo.add_argument("--deterministic", action="store_true", default=True)
    demo.add_argument("--open", action="store_true")
    demo.add_argument("--port", type=int, default=8788)
    demo.add_argument("--json", action="store_true")
    sub.add_parser("serve", help="Start the API + console")
    args = parser.parse_args(argv)

    if args.cmd == "demo":
        run = save(
            execute_run(
                "Order service checkout p99 > 4s; customers report timeouts since 02:15 UTC"
            )
        )
        if args.json:
            print(json.dumps(run.model_dump(), indent=2))
        else:
            _print_run(run)
        if args.open:
            webbrowser.open(f"http://127.0.0.1:{args.port}")
            uvicorn.run("pruva.api:app", host=os.getenv("PRUVA_HOST", "127.0.0.1"), port=args.port, log_level="info")
        return 0

    if args.cmd == "serve":
        uvicorn.run(
            "pruva.api:app",
            host=os.getenv("PRUVA_HOST", "127.0.0.1"),
            port=int(os.getenv("PRUVA_PORT", "8788")),
            reload=False,
        )
        return 0
    return 1


def _print_run(run) -> None:
    print(f"Pruva run {run.run_id}  status={run.status.value}")
    print(f"objective: {run.objective}")
    print("agents:", ", ".join(run.agents))
    print("tasks:")
    for task in run.task_graph:
        print(f"  - {task.id:16} {task.owner:13} {task.status}")
    print("claims:")
    for claim in run.claims:
        print(f"  - [{claim.status.value}] {claim.statement}")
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
