from __future__ import annotations

import os
from typing import Any
from urllib.parse import quote

import httpx

GITHUB_API = "https://api.github.com"


class GitHubError(Exception):
    def __init__(self, status: int, message: str):
        super().__init__(message)
        self.status = status


def _headers() -> dict[str, str]:
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "pruva-settlement/0.1",
        "X-GitHub-Api-Version": "2022-11-28",
    }
    token = os.getenv("GITHUB_TOKEN") or os.getenv("GH_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    return headers


def _get(path: str, client: httpx.Client | None = None) -> dict[str, Any]:
    http = client or httpx.Client(timeout=20.0)
    owns = client is None
    try:
        response = http.get(f"{GITHUB_API}{path}", headers=_headers())
        if response.status_code >= 400:
            raise GitHubError(response.status_code, response.text[:300])
        return response.json()
    finally:
        if owns:
            http.close()


def get_repo(owner: str, repo: str, client: httpx.Client | None = None) -> dict[str, Any]:
    data = _get(f"/repos/{owner}/{repo}", client)
    return {
        "full_name": data.get("full_name"),
        "default_branch": data.get("default_branch"),
        "private": data.get("private"),
        "sha_hint": data.get("pushed_at"),
        "html_url": data.get("html_url"),
    }


def get_commit(owner: str, repo: str, ref: str, client: httpx.Client | None = None) -> dict[str, Any]:
    data = _get(f"/repos/{owner}/{repo}/commits/{quote(ref)}", client)
    commit = data.get("commit") or {}
    return {
        "sha": data.get("sha"),
        "message": (commit.get("message") or "").split("\n", 1)[0],
        "html_url": data.get("html_url"),
        "author": ((commit.get("author") or {}).get("name")),
    }


def get_pr(owner: str, repo: str, number: int, client: httpx.Client | None = None) -> dict[str, Any]:
    data = _get(f"/repos/{owner}/{repo}/pulls/{number}", client)
    return {
        "number": data.get("number"),
        "state": data.get("state"),
        "merged": data.get("merged"),
        "head_sha": (data.get("head") or {}).get("sha"),
        "base": (data.get("base") or {}).get("ref"),
        "html_url": data.get("html_url"),
        "title": data.get("title"),
    }


def get_workflow_status(
    owner: str, repo: str, ref: str, client: httpx.Client | None = None
) -> dict[str, Any]:
    data = _get(f"/repos/{owner}/{repo}/commits/{quote(ref)}/status", client)
    state = data.get("state")
    statuses = [
        {"context": s.get("context"), "state": s.get("state")}
        for s in (data.get("statuses") or [])[:12]
    ]
    # Combined status is often empty when only GitHub Checks exist.
    if not statuses or state in {None, "pending"}:
        try:
            checks = _get(f"/repos/{owner}/{repo}/commits/{quote(ref)}/check-runs", client)
        except GitHubError:
            checks = {}
        runs = checks.get("check_runs") or []
        conclusions = [r.get("conclusion") for r in runs]
        statuses = [
            {"context": r.get("name"), "state": r.get("conclusion") or r.get("status")}
            for r in runs[:12]
        ]
        if conclusions and all(c == "success" for c in conclusions):
            state = "success"
        elif any(c in {"failure", "cancelled", "timed_out"} for c in conclusions):
            state = "failure"
        elif runs:
            state = state or "pending"
    return {
        "state": state,
        "total_count": data.get("total_count") or len(statuses),
        "sha": data.get("sha"),
        "statuses": statuses,
    }


def get_changed_files(
    owner: str, repo: str, ref: str, client: httpx.Client | None = None
) -> dict[str, Any]:
    data = _get(f"/repos/{owner}/{repo}/commits/{quote(ref)}", client)
    files = data.get("files") or []
    return {
        "sha": data.get("sha"),
        "files": [f.get("filename") for f in files[:50]],
        "additions": sum(int(f.get("additions") or 0) for f in files),
        "deletions": sum(int(f.get("deletions") or 0) for f in files),
    }


def collect_release_bundle(
    owner: str,
    repo: str,
    ref: str,
    pr: int | None = None,
    client: httpx.Client | None = None,
) -> dict[str, Any]:
    bundle = {
        "repo": get_repo(owner, repo, client),
        "commit": get_commit(owner, repo, ref, client),
        "workflow": get_workflow_status(owner, repo, ref, client),
        "files": get_changed_files(owner, repo, ref, client),
    }
    if pr is not None:
        bundle["pull_request"] = get_pr(owner, repo, pr, client)
    return bundle
