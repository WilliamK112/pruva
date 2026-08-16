from __future__ import annotations

import hashlib
import json
from typing import Any


class ToolError(Exception):
    def __init__(self, error_type: str, message: str, retryable: bool = True):
        super().__init__(message)
        self.error_type = error_type
        self.retryable = retryable


_TRACE_ATTEMPTS: dict[str, int] = {}
WORLD: dict[str, Any] = {}


def reset_tool_state() -> None:
    _TRACE_ATTEMPTS.clear()
    WORLD.clear()
    WORLD.update({"db.pool.maxSize": 8, "health": "degraded"})


def _digest(payload: Any) -> str:
    blob = json.dumps(payload, sort_keys=True, default=str).encode()
    return hashlib.sha256(blob).hexdigest()[:16]


def monitoring_query(service: str = "order-service") -> dict[str, Any]:
    payload = {
        "service": service,
        "p99_latency_ms": 4200,
        "db_waiters": 64,
        "error_rate": 0.18,
        "alert": "db.pool.exhausted",
    }
    return {"ok": True, "tool": "mock_monitoring", "digest": _digest(payload), "data": payload}


def logs_search(query: str = "pool") -> dict[str, Any]:
    payload = {
        "query": query,
        "hits": [
            {
                "ts": "2026-08-16T02:16:11Z",
                "msg": "HikariPool-1 - Connection is not available, request timed out after 30000ms",
            }
        ],
    }
    return {"ok": True, "tool": "mock_logs", "digest": _digest(payload), "data": payload}


def traces_get(run_key: str = "default") -> dict[str, Any]:
    _TRACE_ATTEMPTS[run_key] = _TRACE_ATTEMPTS.get(run_key, 0) + 1
    if _TRACE_ATTEMPTS[run_key] == 1:
        raise ToolError("timeout", "trace backend timeout", retryable=True)
    payload = {
        "trace_id": "tr_9f2a",
        "spans": [{"name": "GET /checkout", "db_acquire_ms": 30012, "status": "error"}],
    }
    return {"ok": True, "tool": "mock_traces", "digest": _digest(payload), "data": payload}


def config_get() -> dict[str, Any]:
    payload = {
        "key": "db.pool.maxSize",
        "previous": 50,
        "current": WORLD.get("db.pool.maxSize", 8),
        "changed_at": "2026-08-16T02:14:02Z",
        "change_ticket": "CHG-4412",
    }
    return {"ok": True, "tool": "mock_config", "digest": _digest(payload), "data": payload}


def ticket_get() -> dict[str, Any]:
    payload = {
        "ticket": "INC-2201",
        "note": "on-call believes no config change in the last 24h",
        "customer": "checkout timeouts since 02:15",
    }
    return {"ok": True, "tool": "mock_ticket", "digest": _digest(payload), "data": payload}


def probe_health() -> dict[str, Any]:
    payload = {"service": "order-service", "status": WORLD.get("health", "degraded")}
    return {"ok": True, "tool": "mock_probe", "digest": _digest(payload), "data": payload}


def config_apply(key: str, value: Any) -> dict[str, Any]:
    WORLD[key] = value
    if key == "db.pool.maxSize" and value == 50:
        WORLD["health"] = "ok"
    elif key == "db.pool.maxSize" and value == 8:
        WORLD["health"] = "degraded"
    payload = {"key": key, "applied": value, "mode": "simulated", "world": dict(WORLD)}
    return {"ok": True, "tool": "mock_config.apply", "digest": _digest(payload), "data": payload}


TOOLS = {
    "mock_monitoring": monitoring_query,
    "mock_logs": logs_search,
    "mock_traces": traces_get,
    "mock_config": config_get,
    "mock_ticket": ticket_get,
    "mock_probe": probe_health,
    "mock_config.apply": config_apply,
}

reset_tool_state()
