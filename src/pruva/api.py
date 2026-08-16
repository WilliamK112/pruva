from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

from pruva import __version__
from pruva.runtime import decide_approval, execute_run
from pruva.store import get, list_runs, save

WEB = Path(__file__).resolve().parent / "web"
app = FastAPI(title="Pruva", version=__version__, description="The settlement layer for AI agents.")


class StartRequest(BaseModel):
    objective: str = Field(
        default="Order service checkout p99 > 4s; customers report timeouts since 02:15 UTC"
    )
    scenario: str = "db_pool_exhausted"
    collaboration: str = "local"
    github: dict | None = None


class ApproveRequest(BaseModel):
    actor: str = "human.l2"
    decision: str = "approved"


@app.get("/health")
def health() -> dict:
    return {"ok": True, "name": "pruva", "version": __version__}


@app.post("/runs")
def start_run(req: StartRequest) -> dict:
    run = save(
        execute_run(
            req.objective,
            req.scenario,
            collaboration=req.collaboration,
            github=req.github,
        )
    )
    return run.model_dump()


@app.get("/runs")
def runs() -> list[dict]:
    return [r.model_dump() for r in list_runs()]


@app.get("/runs/{run_id}")
def run_detail(run_id: str) -> dict:
    run = get(run_id)
    if not run:
        raise HTTPException(404, "run not found")
    return run.model_dump()


@app.post("/runs/{run_id}/actions/{action_id}/approve")
def approve_action(run_id: str, action_id: str, req: ApproveRequest) -> dict:
    run = get(run_id)
    if not run:
        raise HTTPException(404, "run not found")
    try:
        return save(decide_approval(run, action_id, req.actor, req.decision)).model_dump()
    except StopIteration as exc:
        raise HTTPException(404, "action not found") from exc


@app.post("/runs/{run_id}/actions/{action_id}/reject")
def reject_action(run_id: str, action_id: str, req: ApproveRequest) -> dict:
    req.decision = "rejected"
    return approve_action(run_id, action_id, req)


@app.post("/runs/{run_id}/actions/{action_id}/expire")
def expire_action(run_id: str, action_id: str, req: ApproveRequest) -> dict:
    req.decision = "expired"
    return approve_action(run_id, action_id, req)


@app.get("/")
def index() -> FileResponse:
    return FileResponse(WEB / "index.html")
