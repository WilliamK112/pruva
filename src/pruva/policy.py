from __future__ import annotations

from pruva.models import Risk
from pruva.registry import RISK_ORDER


def gate(risk: Risk) -> dict:
    if RISK_ORDER[risk] <= RISK_ORDER[Risk.R1]:
        return {"allowed": True, "mode": "auto_audit", "needs_human": False}
    if risk is Risk.R2:
        return {
            "allowed": True,
            "mode": "auto_if_rollback",
            "needs_human": False,
            "requires_rollback": True,
        }
    if risk is Risk.R3:
        return {"allowed": False, "mode": "human", "needs_human": True}
    return {"allowed": False, "mode": "multi_party", "needs_human": True}
