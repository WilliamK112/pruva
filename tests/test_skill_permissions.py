from pruva.models import Risk
from pruva.registry import PermissionDenied, invoke
from pruva.runtime import AGENTS


def test_verifier_cannot_execute():
    try:
        invoke(
            "execute_action",
            "verifier",
            AGENTS["verifier"],
            {"action_id": "x"},
            lambda payload: {"status": "nope"},
        )
        raise AssertionError("denied")
    except PermissionDenied:
        pass


def test_investigator_cannot_execute():
    try:
        invoke(
            "execute_action",
            "investigator",
            Risk.R0,
            {"action_id": "x"},
            lambda payload: {"status": "nope"},
        )
        raise AssertionError("denied")
    except PermissionDenied:
        pass
