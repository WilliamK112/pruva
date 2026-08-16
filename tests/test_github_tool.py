import httpx

from pruva.runtime import execute_run
from pruva.tools_github import get_commit, get_repo


def test_github_tool_mocked():
    def handler(request: httpx.Request) -> httpx.Response:
        if request.url.path.endswith("/repos/acme/app"):
            return httpx.Response(200, json={"full_name": "acme/app", "default_branch": "main", "private": False, "html_url": "https://github.com/acme/app"})
        if "/commits/" in request.url.path:
            return httpx.Response(
                200,
                json={"sha": "abc123", "html_url": "https://github.com/acme/app/commit/abc123", "commit": {"message": "fix", "author": {"name": "dev"}}, "files": []},
            )
        return httpx.Response(404, json={"message": "no"})

    transport = httpx.MockTransport(handler)
    client = httpx.Client(transport=transport)
    repo = get_repo("acme", "app", client)
    assert repo["full_name"] == "acme/app"
    commit = get_commit("acme", "app", "abc123", client)
    assert commit["sha"] == "abc123"


def test_github_release_fixture_settlement():
    run = execute_run(
        "Verify whether release is safe to promote",
        "github_release",
        github={
            "fixture": {
                "commit": {"sha": "abc123def", "html_url": "https://example/commit"},
                "workflow": {"state": "success", "sha": "abc123def"},
                "files": {"files": ["src/pruva/runtime.py"]},
            }
        },
    )
    assert any(t.id == "tsk_ci" for t in run.task_graph)
    assert run.claims
    assert any(a.risk.value == "R3" and a.status == "awaiting_approval" for a in run.actions)
