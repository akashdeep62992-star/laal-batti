"""Small GitHub REST client (standard library only).

Reads a token from GITHUB_TOKEN. Public repos need it for job logs.
"""
from __future__ import annotations

import http.client
import json
import os
import re
import threading
import time
import urllib.error
import urllib.parse
import urllib.request

API = "https://api.github.com"
PR_URL = re.compile(r"github\.com/([\w.-]+)/([\w.-]+)/pull/(\d+)")


class GitHubError(Exception):
    pass


class _NoAuthOnRedirect(urllib.request.HTTPRedirectHandler):
    """Logs redirect to a storage host: never send our GitHub token there."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        new = super().redirect_request(req, fp, code, msg, headers, newurl)
        if new is not None and urllib.parse.urlsplit(newurl).hostname != "api.github.com":
            new.remove_header("Authorization")
        return new


_opener = urllib.request.build_opener(_NoAuthOnRedirect)


def token() -> str:
    return os.environ.get("GITHUB_TOKEN", "").strip()


def _request(path: str, raw: bool = False, timeout: int = 30):
    url = path if path.startswith("http") else API + path
    req = urllib.request.Request(url)
    req.add_header("Accept", "application/vnd.github+json")
    req.add_header("User-Agent", "laal-batti")
    tok = token()
    if tok:
        req.add_header("Authorization", "Bearer " + tok)
    try:
        with _opener.open(req, timeout=timeout) as resp:
            body = resp.read()
    except urllib.error.HTTPError as e:
        if e.code == 404:
            raise GitHubError("Not found on GitHub (is the repo public?)") from e
        if e.code in (403, 429):
            raise GitHubError("GitHub rate limit hit, try again in a few minutes") from e
        raise GitHubError(f"GitHub answered {e.code}") from e
    except urllib.error.URLError as e:
        raise GitHubError("Could not reach GitHub") from e
    except (http.client.HTTPException, OSError) as e:  # cut-off downloads, resets
        raise GitHubError("GitHub connection dropped, try again") from e
    if raw:
        return body.decode("utf-8", errors="replace")
    return json.loads(body)


_cache: dict[str, tuple[float, object]] = {}
_lock = threading.Lock()
CACHE_TTL = 120  # seconds; jobs of the same workflow ask the same questions


def get(path: str):
    """GET JSON with a short cache, so parallel job checks don't repeat the same calls."""
    now = time.time()
    with _lock:
        hit = _cache.get(path)
        if hit and now - hit[0] < CACHE_TTL:
            return hit[1]
    data = _request(path)
    with _lock:
        if len(_cache) > 2000:
            _cache.clear()
        _cache[path] = (now, data)
    return data


def parse_pr_url(url: str) -> tuple[str, str, int]:
    m = PR_URL.search(url or "")
    if not m:
        raise GitHubError("Paste a link like https://github.com/owner/repo/pull/123")
    return m.group(1), m.group(2), int(m.group(3))


def pr(owner: str, repo: str, number: int) -> dict:
    return get(f"/repos/{owner}/{repo}/pulls/{number}")


def pr_files(owner: str, repo: str, number: int) -> list[str]:
    files: list[str] = []
    for page in range(1, 4):  # up to 300 files
        batch = get(f"/repos/{owner}/{repo}/pulls/{number}/files?per_page=100&page={page}")
        files += [f["filename"] for f in batch]
        if len(batch) < 100:
            break
    return files


def runs_for_sha(owner: str, repo: str, sha: str) -> list[dict]:
    data = get(f"/repos/{owner}/{repo}/actions/runs?head_sha={sha}&per_page=50")
    return data.get("workflow_runs", [])


def failed_jobs(owner: str, repo: str, run_id: int) -> list[dict]:
    data = get(f"/repos/{owner}/{repo}/actions/runs/{run_id}/jobs?filter=latest&per_page=100")
    return [j for j in data.get("jobs", []) if j.get("conclusion") == "failure"]


def all_jobs(owner: str, repo: str, run_id: int) -> list[dict]:
    """Jobs of every attempt of a run (each job has run_attempt)."""
    data = get(f"/repos/{owner}/{repo}/actions/runs/{run_id}/jobs?filter=all&per_page=100")
    return data.get("jobs", [])


def job_log(owner: str, repo: str, job_id: int) -> str:
    return _request(f"/repos/{owner}/{repo}/actions/jobs/{job_id}/logs", raw=True, timeout=60)


def base_runs(owner: str, repo: str, workflow_id: int, branch: str, before: str) -> list[dict]:
    """Recent finished runs of the same workflow on the base branch, created before `before`."""
    data = get(
        f"/repos/{owner}/{repo}/actions/workflows/{workflow_id}/runs"
        f"?branch={branch}&status=completed&per_page=10&created=<{before}"
    )
    return [r for r in data.get("workflow_runs", []) if r.get("event") in ("push", "schedule")]


def job_conclusion_in_run(owner: str, repo: str, run_id: int, job_name: str) -> str | None:
    data = get(f"/repos/{owner}/{repo}/actions/runs/{run_id}/jobs?filter=latest&per_page=100")
    for j in data.get("jobs", []):
        if j.get("name") == job_name:
            return j.get("conclusion")
    return None
