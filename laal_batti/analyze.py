"""Analyse a pull request: fetch failing CI jobs, parse each log, decide a verdict."""
from __future__ import annotations

import re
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
    seen, picked = {me}, []
    for r in data.get("workflow_runs", []):
        key = ((r.get("head_repository") or {}).get("full_name"), r.get("head_branch"))
        if key not in seen:
            seen.add(key)
            picked.append(r)
    picked = picked[:limit + 2]  # a few spare in case some runs skipped the job

    def conc(r):
        try:
            return gh.job_conclusion_in_run(owner, repo, r["id"], job_name)
        except gh.GitHubError:
            return None

    with ThreadPoolExecutor(max_workers=len(picked) or 1) as ex:
        results = [c for c in ex.map(conc, picked) if c in ("success", "failure")][:limit]
    return {"checked": len(results), "failing": sum(c == "failure" for c in results)}


MATRIX_BITS = re.compile(r"(\(.*?\)|\[.*?\]|\b(?:ubuntu|windows|macos|linux|win|mac)[\w.-]*|\bnode-?\d+\S*|"
                         r"\b(?:py|python|pypy|graalpy)?\s?3\.?\d+\w*|\bshard \d+/\d+|\b\d+/\d+\b)", re.I)


def matrix_key(name: str) -> str:
    """'Test (ubuntu-latest, 3.12)' and 'Test (windows-latest, 3.13)' -> same key."""
    return re.sub(r"[\s,/:-]+", " ", MATRIX_BITS.sub(" ", name)).strip().lower()


def siblings(all_jobs: list[dict], job: dict) -> dict:
    """Matrix siblings of a job in the same run (latest attempt): how many ran, how many failed,
    and whether this same job passed in an earlier attempt of this run."""
    key = matrix_key(job["name"])
    latest: dict[str, dict] = {}
    earlier_pass = False
    for j in all_jobs:
        if j["name"] == job["name"] and j.get("run_attempt", 1) < job.get("run_attempt", 1) \
                and j.get("conclusion") == "success":
            earlier_pass = True
        if matrix_key(j["name"]) != key:
            continue
        old = latest.get(j["name"])
        if old is None or j.get("run_attempt", 1) > old.get("run_attempt", 1):
            latest[j["name"]] = j
    done = [j for j in latest.values() if j.get("conclusion") in ("success", "failure")]
    return {"total": len(done), "failed": sum(j["conclusion"] == "failure" for j in done),
            "earlier_attempt_passed": earlier_pass}


def analyse_job(owner, repo, run, job, files, base_branch, all_jobs=None) -> dict:
    # the log, the base-branch status and the other-PRs status are independent: fetch them together
    with ThreadPoolExecutor(max_workers=3) as ex:
        f_log = ex.submit(gh.job_log, owner, repo, job["id"])
        f_base = ex.submit(base_status, owner, repo, run, job["name"], base_branch)
        f_others = ex.submit(others_status, owner, repo, run, job["name"])
        raw = f_log.result()
        status = f_base.result()
        others = f_others.result() if status is None else {}
    log = "\n".join(clean_line(l) for l in raw.splitlines()[-30000:])
    failed_steps = [s["name"] for s in job.get("steps", []) if s.get("conclusion") == "failure"]
    found = find(log, job["name"], failed_steps)
    sib = siblings(all_jobs or [], job)
    result = decide(found, files, status, others, sib)
    return {
        "workflow": run["name"],
        "job": job["name"],
        "job_url": job.get("html_url", ""),
        "failed_steps": failed_steps,
        "base_status": status,
        "others": others,
        "siblings": sib,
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

    with ThreadPoolExecutor(max_workers=3) as ex:
        f_files = ex.submit(gh.pr_files, owner, repo, number)
        f_runs = ex.submit(gh.runs_for_sha, owner, repo, sha)
        f_other = ex.submit(other_checks, owner, repo, sha)
        files, runs, others_failing = f_files.result(), f_runs.result(), f_other.result()
    running = sum(1 for r in runs if r.get("status") != "completed")
    failed_runs = [r for r in runs if r.get("conclusion") == "failure"]
    pairs = []
    with ThreadPoolExecutor(max_workers=max(1, len(failed_runs))) as ex:
        jobs_by_run = dict(zip([r["id"] for r in failed_runs],
                               ex.map(lambda r: gh.all_jobs(owner, repo, r["id"]), failed_runs)))
    for run in failed_runs:
        latest = {}
        for j in jobs_by_run[run["id"]]:
            if j["name"] not in latest or j.get("run_attempt", 1) > latest[j["name"]].get("run_attempt", 1):
                latest[j["name"]] = j
        for job in latest.values():
            if job.get("conclusion") == "failure":
                pairs.append((run, job))
    total_failed = len(pairs)
    pairs = pairs[:MAX_JOBS]
    with ThreadPoolExecutor(max_workers=6) as ex:
        jobs = list(ex.map(lambda p: _safe(owner, repo, p[0], p[1], files, pr["base"]["ref"],
                                           jobs_by_run[p[0]["id"]]), pairs))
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
        "other_checks": others_failing,
        "overall": jobs[0]["verdict"] if jobs else ("running" if running else "green"),
    }
    _cache[key] = (time.time(), result)
    return result


def _safe(owner, repo, run, job, files, base_branch, all_jobs=None):
    try:
        return analyse_job(owner, repo, run, job, files, base_branch, all_jobs)
    except gh.GitHubError as e:
        return {"workflow": run["name"], "job": job["name"], "job_url": job.get("html_url", ""),
                "failed_steps": [], "base_status": None, "found": None, "verdict": "unknown",
                "title": "Could not read this job's log", "light": "grey", "confidence": "low",
                "reasons": [str(e)], "hits": [], "frame_hits": []}
