from __future__ import annotations

import json
import sqlite3
from pathlib import Path

from pruva.models import Run
from pruva.storage.base import RunStore

_SCHEMA = """
CREATE TABLE IF NOT EXISTS runs (
  run_id TEXT PRIMARY KEY,
  status TEXT,
  scenario TEXT,
  collaboration TEXT,
  payload TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS tasks (
  run_id TEXT, task_id TEXT, owner TEXT, status TEXT, goal TEXT,
  PRIMARY KEY (run_id, task_id)
);
CREATE TABLE IF NOT EXISTS claims (
  run_id TEXT, claim_id TEXT, status TEXT, claim_type TEXT, statement TEXT,
  PRIMARY KEY (run_id, claim_id)
);
CREATE TABLE IF NOT EXISTS evidence (
  run_id TEXT, evidence_id TEXT, source TEXT, digest TEXT, grade TEXT,
  PRIMARY KEY (run_id, evidence_id)
);
CREATE TABLE IF NOT EXISTS conflicts (
  run_id TEXT, conflict_id TEXT, status TEXT, reason TEXT,
  PRIMARY KEY (run_id, conflict_id)
);
CREATE TABLE IF NOT EXISTS verdicts (
  run_id TEXT, verdict_id TEXT, claim_id TEXT, status TEXT, layer TEXT,
  PRIMARY KEY (run_id, verdict_id)
);
CREATE TABLE IF NOT EXISTS actions (
  run_id TEXT, action_id TEXT, risk TEXT, status TEXT, title TEXT,
  PRIMARY KEY (run_id, action_id)
);
CREATE TABLE IF NOT EXISTS approvals (
  run_id TEXT, approval_id TEXT, action_id TEXT, actor TEXT, decision TEXT,
  PRIMARY KEY (run_id, approval_id)
);
CREATE TABLE IF NOT EXISTS traces (
  run_id TEXT, span_id TEXT, agent_id TEXT, skill_id TEXT, status TEXT,
  PRIMARY KEY (run_id, span_id)
);
CREATE TABLE IF NOT EXISTS lessons (
  run_id TEXT, lesson_id TEXT, epistemic TEXT, statement TEXT,
  PRIMARY KEY (run_id, lesson_id)
);
"""

_CHILD_TABLES = (
    "tasks",
    "claims",
    "evidence",
    "conflicts",
    "verdicts",
    "actions",
    "approvals",
    "traces",
    "lessons",
)


class SqliteStore(RunStore):
    def __init__(self, path: str | Path = "data/pruva.db") -> None:
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self._conn() as conn:
            conn.executescript(_SCHEMA)
            cols = {row[1] for row in conn.execute("PRAGMA table_info(runs)")}
            for name, typ in (("status", "TEXT"), ("scenario", "TEXT"), ("collaboration", "TEXT")):
                if name not in cols:
                    conn.execute(f"ALTER TABLE runs ADD COLUMN {name} {typ}")

    def _conn(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.path)
        conn.row_factory = sqlite3.Row
        return conn

    def save(self, run: Run) -> Run:
        payload = json.dumps(run.model_dump(mode="json"))
        with self._conn() as conn:
            conn.execute(
                "INSERT OR REPLACE INTO runs(run_id, status, scenario, collaboration, payload) "
                "VALUES (?, ?, ?, ?, ?)",
                (run.run_id, run.status.value, run.scenario, run.collaboration, payload),
            )
            for table in _CHILD_TABLES:
                conn.execute(f"DELETE FROM {table} WHERE run_id = ?", (run.run_id,))
            conn.executemany(
                "INSERT INTO tasks VALUES (?, ?, ?, ?, ?)",
                [(run.run_id, t.id, t.owner, t.status, t.goal) for t in run.task_graph],
            )
            conn.executemany(
                "INSERT INTO claims VALUES (?, ?, ?, ?, ?)",
                [
                    (run.run_id, c.claim_id, c.status.value, c.claim_type, c.statement)
                    for c in run.claims
                ],
            )
            conn.executemany(
                "INSERT INTO evidence VALUES (?, ?, ?, ?, ?)",
                [
                    (run.run_id, e.evidence_id, e.source, e.digest, e.authority_grade.value)
                    for e in run.evidence
                ],
            )
            conn.executemany(
                "INSERT INTO conflicts VALUES (?, ?, ?, ?)",
                [(run.run_id, c.conflict_id, c.status, c.reason) for c in run.conflicts],
            )
            conn.executemany(
                "INSERT INTO verdicts VALUES (?, ?, ?, ?, ?)",
                [
                    (run.run_id, v.verdict_id, v.claim_id, v.status.value, v.layer)
                    for v in run.verdicts
                ],
            )
            conn.executemany(
                "INSERT INTO actions VALUES (?, ?, ?, ?, ?)",
                [
                    (run.run_id, a.action_id, a.risk.value, a.status, a.title)
                    for a in run.actions
                ],
            )
            approvals = [
                (run.run_id, rec.approval_id, rec.action_id, rec.actor, rec.decision)
                for action in run.actions
                for rec in action.approvals
            ]
            if approvals:
                conn.executemany("INSERT INTO approvals VALUES (?, ?, ?, ?, ?)", approvals)
            conn.executemany(
                "INSERT INTO traces VALUES (?, ?, ?, ?, ?)",
                [
                    (run.run_id, s.span_id, s.agent_id, s.skill_id, s.status)
                    for s in run.traces
                ],
            )
            conn.executemany(
                "INSERT INTO lessons VALUES (?, ?, ?, ?)",
                [
                    (run.run_id, lesson.lesson_id, lesson.epistemic.value, lesson.statement)
                    for lesson in run.lessons
                ],
            )
        return run

    def get(self, run_id: str) -> Run | None:
        with self._conn() as conn:
            row = conn.execute("SELECT payload FROM runs WHERE run_id = ?", (run_id,)).fetchone()
        if not row:
            return None
        return Run.model_validate_json(row["payload"])

    def list_runs(self) -> list[Run]:
        with self._conn() as conn:
            rows = conn.execute("SELECT payload FROM runs").fetchall()
        return [Run.model_validate_json(r["payload"]) for r in rows]

    def count(self, table: str, run_id: str) -> int:
        if table not in _CHILD_TABLES and table != "runs":
            raise ValueError(table)
        with self._conn() as conn:
            row = conn.execute(
                f"SELECT COUNT(*) AS n FROM {table} WHERE run_id = ?", (run_id,)
            ).fetchone()
        return int(row["n"])
