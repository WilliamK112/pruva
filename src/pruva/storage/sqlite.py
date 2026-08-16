from __future__ import annotations

import json
import sqlite3
from pathlib import Path

from pruva.models import Run
from pruva.storage.base import RunStore


class SqliteStore(RunStore):
    def __init__(self, path: str | Path = "data/pruva.db") -> None:
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self._conn() as conn:
            conn.execute(
                "CREATE TABLE IF NOT EXISTS runs (run_id TEXT PRIMARY KEY, payload TEXT NOT NULL)"
            )

    def _conn(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.path)
        conn.row_factory = sqlite3.Row
        return conn

    def save(self, run: Run) -> Run:
        payload = json.dumps(run.model_dump(mode="json"))
        with self._conn() as conn:
            conn.execute(
                "INSERT OR REPLACE INTO runs(run_id, payload) VALUES (?, ?)",
                (run.run_id, payload),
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
