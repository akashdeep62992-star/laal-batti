"""Analyse a pull request: fetch failing CI jobs, parse each log, decide a verdict."""
from __future__ import annotations

import time
from collections import defaultdict, deque
from concurrent.futures import ThreadPoolExecutor

from . import github as gh
from .logs import clean_line
from .parse import find
from .verdict import decide

MAX_JOBS = 6
ORDER = ["yours", "rule", "elsewhere", "unknown", "flaky", "main", "infra"]  # most urgent first
_cache: dict[tuple, tuple[float, dict]] = {}
CACHE_SECONDS = 600
CHECKS_PER_HOUR = 20
_seen: dict[str, deque] = defaultdict(deque)


def allow(client: str) -> bool:
    """At most CHECKS_PER_HOUR live PR checks per visitor, to protect the GitHub token's limit."""
    now = time.time()
    q = _seen[client]
    while q and now - q[0] > 3600:
        q.popleft()
    if len(q) >= CHECKS_PER_HOUR:
        return False
    q.append(now)
    return True


def base_status(owner, repo, run, job_name, base_branch) -> str | None:
    """Conclusion of the same job in the latest finished base-branch run before this PR run."""
    try:
        for br in gh.base_runs(owner, repo, run["workflow_id"], base_branch, run["created_at"])[:3]:
            c = gh.job_conclusion_in_run(owner, repo, br["id"], job_name)
            if c in ("success", "failure"):
                return c
    except gh.GitHubError:
        return None
    return None


def others_status(owner, repo, run, job_name, limit=5) -> dict:
    """How many other recent PRs had the same job fail (in runs started before this one)."""
    try:
        data = gh.get(f"/repos/{owner}/{repo}/actions/workflows/{run['workflow_id']}/runs"
                      f"?event=pull_request&status=completed&per_page=20&created=<{run['created_at']}")
    except gh.GitHubError:
        return {"checked": 0, "failing": 0}
    me = ((run.get("head_repository") or {}).get("full_name"), run.get("head_branch"))
    seen, checked, failing = {me}, 0, 0
    for r in data.get("workflow_runs", []):
        key = ((r.get("head_repository") or {}).get("full_name"), r.get("head_branch"))
        if key in seen:
            continue
        seen.add(key)
        try:
            c = gh.job_conclusion_in_run(owner, repo, r["id"], job_name)
        except gh.GitHubError:
            continue
        if c in ("success", "failure"):
            checked += 1
            failing += c == "failure"
        if checked >= limit:
            break
    return {"checked": checked, "failing": failing}


def analyse_job(owner, repo, run, job, files, base_branch) -> dict:
    log = "\n".join(clean_line(l) for l in gh.job_log(owner, repo, job["id"]).splitlines()[-30000:])
    failed_steps = [s["name"] for s in job.get("steps", []) if s.get("conclusion") == "failure"]
    found = find(log, job["name"], failed_steps)
    status = base_status(owner, repo, run, job["name"], base_branch)
    others = others_status(owner, repo, run, job["name"]) if status is None else {}
    result = decide(found, files, status, others)
    return {
        "workflow": run["name"],
        "job": job["name"],
        "job_url": job.get("html_url", ""),
        "failed_steps": failed_steps,
        "base_status": status,
        "others": others,
        "found": found,
        **result,
    }


def other_checks(owner, repo, sha) -> list[dict]:
    """Failing checks that are not GitHub Actions (CLA bots, docs builds, coverage...)."""
    out = []
    try:
        st = gh.get(f"/repos/{owner}/{repo}/commits/{sha}/status")
        for s in st.get("statuses", []):
            if s.get("state") in ("failure", "error"):
                out.append({"name": s.get("context", ""), "text": s.get("description") or "", "url": s.get("target_url") or ""})
        cr = gh.get(f"/repos/{owner}/{repo}/commits/{sha}/check-runs?per_page=100&filter=latest")
        for c in cr.get("check_runs", []):
            if c.get("conclusion") == "failure" and (c.get("app") or {}).get("slug") != "github-actions":
                o = c.get("output") or {}
                out.append({"name": c.get("name", ""), "text": (o.get("title") or o.get("summary") or "")[:300],
                            "url": c.get("html_url") or ""})
    except gh.GitHubError:
        pass
    return out


def analyse_pr(url: str) -> dict:
    owner, repo, number = gh.parse_pr_url(url)
    pr = gh.pr(owner, repo, number)
    sha = pr["head"]["sha"]
    key = (owner.lower(), repo.lower(), number, sha)
    hit = _cache.get(key)
    if hit and time.time() - hit[0] < CACHE_SECONDS:
        return hit[1]

    files = gh.pr_files(owner, repo, number)
    runs = gh.runs_for_sha(owner, repo, sha)
    running = sum(1 for r in runs if r.get("status") != "completed")
    failed_runs = [r for r in runs if r.get("conclusion") == "failure"]
    pairs = []
    for run in failed_runs:
        for job in gh.failed_jobs(owner, repo, run["id"]):
            pairs.append((run, job))
    total_failed = len(pairs)
    pairs = pairs[:MAX_JOBS]
    with ThreadPoolExecutor(max_workers=4) as ex:
        jobs = list(ex.map(lambda p: _safe(owner, repo, p[0], p[1], files, pr["base"]["ref"]), pairs))
    jobs.sort(key=lambda j: ORDER.index(j["verdict"]))
    result = {
        "repo": f"{owner}/{repo}",
        "number": number,
        "title": pr["title"],
        "url": pr["html_url"],
        "author": (pr.get("user") or {}).get("login", ""),
        "base": pr["base"]["ref"],
        "head_sha": sha[:8],
        "changed_files": files,
        "runs_total": len(runs),
        "runs_running": running,
        "jobs": jobs,
        "more_jobs": total_failed - len(pairs),
        "other_checks": other_checks(owner, repo, sha),
        "overall": jobs[0]["verdict"] if jobs else ("running" if running else "green"),
    }
    _cache[key] = (time.time(), result)
    return result


def _safe(owner, repo, run, job, files, base_branch):
    try:
        return analyse_job(owner, repo, run, job, files, base_branch)
    except gh.GitHubError as e:
        return {"workflow": run["name"], "job": job["name"], "job_url": job.get("html_url", ""),
                "failed_steps": [], "base_status": None, "found": None, "verdict": "unknown",
                "title": "Could not read this job's log", "light": "grey", "confidence": "low",
                "reasons": [str(e)], "hits": [], "frame_hits": []}
