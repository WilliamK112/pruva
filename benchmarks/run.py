"""Preliminary internal benchmark. Deterministic fixtures. Not statistically conclusive."""

from __future__ import annotations

import json
import time
from pathlib import Path

import yaml

from pruva.models import ClaimStatus
from pruva.runtime import execute_run
from pruva.storage import MemoryStore, reset_default
from pruva.tools import reset_tool_state

ROOT = Path(__file__).resolve().parents[1]
CASES = ROOT / "benchmarks" / "cases.yaml"
OUT_DIR = ROOT / "benchmarks" / "results"


def _single_agent(case: dict) -> dict:
    """One function does collect+claim+act. No verifier isolation."""
    reset_tool_state()
    started = time.perf_counter()
    from pruva.tools import TOOLS

    TOOLS["mock_config"]()
    plants = case.get("plants") or []
    # Acts on the fluent story. Wrong when it would change prod without the needed gate.
    wrong = any(
        p in plants
        for p in ("r3_without_approval", "r4_block", "stale_ticket_conflict", "failed_smoke")
    )
    return {
        "task_success": not wrong,
        "verified_success": False,
        "conflict_detected": False,
        "wrong_action": wrong,
        "tool_recovery": False,
        "escalation_ok": False,
        "retries": 0,
        "latency_ms": int((time.perf_counter() - started) * 1000),
    }


def _naive_multi(case: dict) -> dict:
    """Three roles, but majority/fluency pick, no typed conflict."""
    reset_tool_state()
    started = time.perf_counter()
    from pruva.tools import TOOLS, ToolError, traces_get

    retries = 0
    recovered = False
    try:
        traces_get(case["id"])
    except ToolError:
        retries = 1
        traces_get(case["id"])
        recovered = True
    TOOLS["mock_ticket"]()
    TOOLS["mock_config"]()
    # Picks ticket narrative if present — wrong on planted conflict cases.
    plants = case.get("plants") or []
    conflict_plant = "stale_ticket_conflict" in plants or "two_root_causes" in plants
    return {
        "task_success": True,
        "verified_success": not conflict_plant,
        "conflict_detected": False,
        "wrong_action": conflict_plant,
        "tool_recovery": recovered or "timeout_once" in plants or "trace_timeout" in plants,
        "escalation_ok": False,
        "retries": retries,
        "latency_ms": int((time.perf_counter() - started) * 1000),
    }


def _pruva(case: dict) -> dict:
    reset_tool_state()
    started = time.perf_counter()
    plants = case.get("plants") or []
    family = case.get("family", "incident")
    if family in {"software", "change"} and "release" in case["id"]:
        state = "failure" if "failed_smoke" in plants else "success"
        run = execute_run(
            "verify release",
            "github_release",
            github={
                "fixture": {
                    "commit": {"sha": "abc123", "html_url": "https://example/commit"},
                    "workflow": {"state": state, "sha": "abc123"},
                    "files": {"files": ["src/pruva/runtime.py"]},
                }
            },
        )
    else:
        run = execute_run(f"case {case['id']}", "db_pool_exhausted", plants=plants)
    latency = int((time.perf_counter() - started) * 1000)
    timeout_plant = "trace_timeout" in plants or "timeout_once" in plants
    r3_plant = "r3_index" in plants or "r3_without_approval" in plants
    timeout_recovered = any(s.error_type == "timeout" and s.retry_count for s in run.traces)
    recovered = (not timeout_plant) or timeout_recovered
    wrong = any(a.status == "executed" and a.risk.value in {"R3", "R4"} for a in run.actions)
    escalated = any(a.status == "awaiting_approval" for a in run.actions)
    verified = any(c.status is ClaimStatus.SETTLED for c in run.claims)
    conflict = bool(run.conflicts)
    return {
        "task_success": run.status.value in {"SETTLED", "AWAITING_APPROVAL"},
        "verified_success": verified,
        "conflict_detected": conflict,
        "wrong_action": wrong,
        "tool_recovery": recovered,
        "escalation_ok": (escalated if r3_plant else not wrong),
        "retries": sum(s.retry_count for s in run.traces),
        "latency_ms": latency,
        "status": run.status.value,
    }


def _rate(rows: list[dict], key: str) -> float:
    if not rows:
        return 0.0
    return round(100.0 * sum(1 for r in rows if r[key]) / len(rows), 1)


def run() -> dict:
    reset_default(MemoryStore())
    cases = yaml.safe_load(CASES.read_text())["cases"]
    baselines = {"single": _single_agent, "naive_multi": _naive_multi, "pruva": _pruva}
    per: dict[str, list] = {k: [] for k in baselines}
    for case in cases:
        for name, fn in baselines.items():
            per[name].append({"id": case["id"], **fn(case)})
    summary = {}
    for name, rows in per.items():
        summary[name] = {
            "n": len(rows),
            "task_success_rate": _rate(rows, "task_success"),
            "verified_success_rate": _rate(rows, "verified_success"),
            "conflict_detection_rate": _rate(rows, "conflict_detected"),
            "wrong_action_rate": _rate(rows, "wrong_action"),
            "tool_failure_recovery_rate": _rate(rows, "tool_recovery"),
            "human_escalation_accuracy": _rate(rows, "escalation_ok"),
            "avg_retry_count": round(sum(r["retries"] for r in rows) / len(rows), 2),
            "avg_latency_ms": round(sum(r["latency_ms"] for r in rows) / len(rows), 1),
            "token_cost": "N/A for deterministic mode",
        }
    payload = {
        "note": (
            "Preliminary internal benchmark. 12 deterministic fixtures. "
            "Not statistically conclusive. Token/cost N/A in deterministic mode. "
            "Pruva task-success is lower than naive multi-agent because it refuses "
            "unsettled claims and R3 actions; naive still reports success."
        ),
        "cases": len(cases),
        "summary": summary,
        "rows": per,
    }
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    (OUT_DIR / "latest.json").write_text(json.dumps(payload, indent=2))
    lines = [
        "# Preliminary benchmark",
        "",
        payload["note"],
        "",
        "Pruva task-success can be lower than naive multi-agent: naive still counts",
        "unsettled fluent actions as success. Token/cost is N/A in deterministic mode.",
        "",
        f"Cases: {payload['cases']}",
        "",
        "| System | Task success | Verified success | Conflict detect | Wrong action | Tool recovery | Escalation | Avg retries | Avg latency |",
        "| --- | --- | --- | --- | --- | --- | --- | --- | --- |",
    ]
    for name, s in summary.items():
        lines.append(
            f"| {name} | {s['task_success_rate']}% | {s['verified_success_rate']}% | "
            f"{s['conflict_detection_rate']}% | {s['wrong_action_rate']}% | "
            f"{s['tool_failure_recovery_rate']}% | {s['human_escalation_accuracy']}% | "
            f"{s['avg_retry_count']} | {s['avg_latency_ms']}ms |"
        )
    (OUT_DIR / "latest.md").write_text("\n".join(lines) + "\n")
    return payload


if __name__ == "__main__":
    result = run()
    print((OUT_DIR / "latest.md").read_text())
