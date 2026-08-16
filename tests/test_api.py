from fastapi.testclient import TestClient

from pruva.api import app

client = TestClient(app)


def test_health_and_demo_run():
    assert client.get("/health").json()["ok"] is True
    created = client.post("/runs", json={}).json()
    assert created["conflicts"]
    fetched = client.get(f"/runs/{created['run_id']}").json()
    assert fetched["run_id"] == created["run_id"]
    blocked = next(a for a in created["actions"] if a["status"] == "awaiting_approval")
    approved = client.post(
        f"/runs/{created['run_id']}/actions/{blocked['action_id']}/approve",
        json={"actor": "human.l2"},
    ).json()
    assert any(a["status"] == "approved" for a in approved["actions"])
