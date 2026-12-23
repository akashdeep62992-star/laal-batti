"""Collect real failed CI jobs from public pull requests, for building and testing Laal Batti.

For each case we save what was known at the time (log, PR files, base-branch status)
and what happened later (rerun result, later commits), which we use only for labelling.

Run: GITHUB_TOKEN=... python tools/collect_cases.py
"""
from __future__ import annotations

import json
import pathlib
import sys
import time

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))

from laal_batti import github as gh  # noqa: E402
from laal_batti.analyze import others_status  # noqa: E402
from laal_batti.logs import clean_line  # noqa: E402

OUT = pathlib.Path(__file__).resolve().parents[1] / "data" / "raw"  # all cases; batches are listed in data/batch_*.txt
REPOS = [
    "sympy/sympy", "apache/airflow", "pandas-dev/pandas", "pydantic/pydantic",
    "projectmesa/mesa", "apache/iceberg-python", "astropy/astropy", "matplotlib/matplotlib",
    "open-telemetry/opentelemetry-python-contrib", "tox-dev/tox", "python/mypy",
    "Automattic/mongoose", "vitejs/vite", "prettier/prettier", "apache/superset",
    "huggingface/transformers", "pytest-dev/pytest", "psf/black",
]
PER_REPO = 5


def find_pr(owner: str, repo: str, sha: str) -> int | None:
    res = gh.get(f"/search/issues?q=repo:{owner}/{repo}+sha:{sha}+type:pr")
    time.sleep(6.6)  # search API: 30 a minute, shared by 3 collectors
    items = res.get("items", [])
    return items[0]["number"] if items else None


def later_status(owner, repo, run, job_name):
    """Did a re-run of this same run pass this job? (future info, labels only)"""
    if run.get("run_attempt", 1) > 1:
        return None
    try:
        att = gh.get(f"/repos/{owner}/{repo}/actions/runs/{run['id']}/attempts/2/jobs?per_page=100")
    except gh.GitHubError:
        return None
    for j in att.get("jobs", []):
        if j["name"] == job_name:
            return j.get("conclusion")
    return None


def collect(full: str) -> int:
    owner, repo = full.split("/")
    runs = gh.get(
        f"/repos/{owner}/{repo}/actions/runs?event=pull_request&status=failure&per_page=40"
    ).get("workflow_runs", [])
    seen_branches, saved, per_job = set(), 0, {}
    for run in runs:
        if saved >= PER_REPO:
            break
        key = (run["head_repository"] or {}).get("full_name", "") + run["head_branch"]
        if key in seen_branches:
            continue
        seen_branches.add(key)
        jobs = gh.failed_jobs(owner, repo, run["id"])
        if not jobs:
            continue
        job = jobs[0]
        if per_job.get(job['name'], 0) >= 2:
            continue
        number = find_pr(owner, repo, run["head_sha"])
        if not number:
            continue
        try:
            pr = gh.pr(owner, repo, number)
            files = gh.pr_files(owner, repo, number)
            log = gh.job_log(owner, repo, job["id"])
        except gh.GitHubError as e:
            print("  skip", number, e)
            continue
        base = pr["base"]["ref"]
        base_conc = None
        try:
            for br in gh.base_runs(owner, repo, run["workflow_id"], base, run["created_at"])[:3]:
                c = gh.job_conclusion_in_run(owner, repo, br["id"], job["name"])
                if c in ("success", "failure"):
                    base_conc = c
                    break
        except gh.GitHubError:
            pass
        case = {
            "id": f"{owner}__{repo}__{job['id']}",
            "repo": full,
            "pr": number,
            "pr_title": pr["title"],
            "pr_state": pr["state"],
            "merged": bool(pr.get("merged_at")),
            "base": base,
            "head_sha": run["head_sha"],
            "pr_head_now": pr["head"]["sha"],
            "workflow": run["name"],
            "workflow_id": run["workflow_id"],
            "run_id": run["id"],
            "run_created": run["created_at"],
            "job_id": job["id"],
            "job_name": job["name"],
            "failed_steps": [s["name"] for s in job.get("steps", []) if s.get("conclusion") == "failure"],
            "files": files,
            "base_job_conclusion": base_conc,
            "rerun_conclusion": later_status(owner, repo, run, job["name"]),
            "others": others_status(owner, repo, run, job["name"]),
            "log": "\n".join(clean_line(l) for l in log.splitlines()[-30000:]),
        }
        (OUT / f"{case['id']}.json").write_text(json.dumps(case, indent=1), encoding="utf-8")
        saved += 1
        per_job[job['name']] = per_job.get(job['name'], 0) + 1
        print(f"  {full}#{number} {job['name'][:50]} base={base_conc}")
    return saved


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    total = 0
    for full in (sys.argv[1:] or REPOS):
        print(full)
        try:
            total += collect(full)
        except gh.GitHubError as e:
            print("  repo error", e)
    print("saved", total)


if __name__ == "__main__":
    main()
