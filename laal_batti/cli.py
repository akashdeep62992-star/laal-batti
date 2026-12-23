"""Command line and GitHub Action entry point.

python -m laal_batti.cli https://github.com/owner/repo/pull/123          # print markdown
python -m laal_batti.cli --comment                                         # inside the Action: comment on the PR

In the Action it reads GITHUB_REPOSITORY and the workflow_run event, finds the PR,
and creates or updates one comment marked <!-- laal-batti -->. It never runs the PR's code.
"""
from __future__ import annotations

import json
import os
import sys
import urllib.request

from . import analyze, github, report


def pr_from_event() -> str | None:
    path = os.environ.get("GITHUB_EVENT_PATH")
    repo = os.environ.get("GITHUB_REPOSITORY", "")
    if not path or not repo:
        return None
    ev = json.loads(open(path, encoding="utf-8").read())
    run = ev.get("workflow_run") or {}
    prs = run.get("pull_requests") or []
    if prs:
        return f"https://github.com/{repo}/pull/{prs[0]['number']}"
    sha = run.get("head_sha") or (ev.get("pull_request") or {}).get("head", {}).get("sha")
    if (ev.get("pull_request") or {}).get("number"):
        return f"https://github.com/{repo}/pull/{ev['pull_request']['number']}"
    if sha:  # PRs from forks: workflow_run has no pull_requests, so search by commit
        res = github.get(f"/search/issues?q=repo:{repo}+sha:{sha}+type:pr")
        if res.get("items"):
            return f"https://github.com/{repo}/pull/{res['items'][0]['number']}"
    return None


def _api(method: str, path: str, body: dict | None = None):
    req = urllib.request.Request(github.API + path, method=method,
                                 data=json.dumps(body).encode() if body is not None else None)
    req.add_header("Authorization", "Bearer " + github.token())
    req.add_header("Accept", "application/vnd.github+json")
    req.add_header("Content-Type", "application/json")
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read() or b"{}")


def upsert_comment(pr_url: str, text: str) -> str:
    owner, repo, number = github.parse_pr_url(pr_url)
    comments = _api("GET", f"/repos/{owner}/{repo}/issues/{number}/comments?per_page=100")
    mine = next((c for c in comments if report.MARKER in (c.get("body") or "")), None)
    if mine:
        _api("PATCH", f"/repos/{owner}/{repo}/issues/comments/{mine['id']}", {"body": text})
        return "updated"
    _api("POST", f"/repos/{owner}/{repo}/issues/{number}/comments", {"body": text})
    return "created"


def main(argv: list[str]) -> int:
    comment = "--comment" in argv
    args = [a for a in argv if not a.startswith("--")]
    url = args[0] if args else pr_from_event()
    if not url:
        print("No pull request found for this event; nothing to do.")
        return 0
    result = analyze.analyse_pr(url)
    if not result["jobs"]:
        print(f"{url}: no failing GitHub Actions jobs.")
        return 0
    text = report.markdown(result, os.environ.get("LAAL_BATTI_URL", "").rstrip("/"))
    print(text)
    if comment:
        print("comment", upsert_comment(url, text))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
