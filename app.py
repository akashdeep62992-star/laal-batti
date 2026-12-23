"""Laal Batti web app: paste a GitHub PR link, see whose problem each red CI job is."""
from __future__ import annotations

import json
from pathlib import Path

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from laal_batti import analyze, explain, github, steps
from laal_batti.parse import find
from laal_batti.verdict import decide

explain._load_dotenv()  # local .env (GITHUB_TOKEN, ADAPTION_API_KEY); on Render these are real env vars
ROOT = Path(__file__).resolve().parent
SAMPLES = ROOT / "data" / "samples"
app = FastAPI(title="Laal Batti")
app.mount("/static", StaticFiles(directory=ROOT / "static"), name="static")


class AnalyzeIn(BaseModel):
    url: str


def client_id(request: Request) -> str:
    fwd = request.headers.get("x-forwarded-for", "")
    return fwd.split(",")[0].strip() if fwd else (request.client.host if request.client else "local")


def finish(result: dict, client: str) -> dict:
    """Add next steps, commands and the explanation to every job."""
    for job in result["jobs"]:
        job["advice"] = steps.advice(job)
        job["commands"] = steps.commands(job)
        job["explain"] = explain.explain(job, result["changed_files"], client=client)
    return result


@app.get("/")
def index():
    return FileResponse(ROOT / "static" / "index.html")


@app.get("/api/health")
def health():
    return {"ok": True, "github_token": bool(github.token()), "ai": bool(explain.api_key())}


@app.post("/api/analyze")
def analyze_pr(body: AnalyzeIn, request: Request):
    client = client_id(request)
    if not analyze.allow(client):
        raise HTTPException(429, "Too many checks from you this hour. Try a sample, or come back later.")
    try:
        result = analyze.analyse_pr(body.url)
    except github.GitHubError as e:
        raise HTTPException(400, str(e)) from e
    return finish(result, client)


def _sample_files():
    return sorted(SAMPLES.glob("*.json"))


@app.get("/api/samples")
def samples():
    out = []
    for p in _sample_files():
        c = json.loads(p.read_text(encoding="utf-8"))
        r = replay(c)["jobs"][0]
        out.append({"id": p.stem, "repo": c["repo"], "pr": c["pr"], "title": c["pr_title"],
                    "job": c["job_name"], "light": r["light"], "verdict": r["verdict"]})
    return out


@app.get("/api/samples/{sid}")
def sample(sid: str, request: Request):
    p = SAMPLES / f"{sid}.json"
    if not p.resolve().parent == SAMPLES.resolve() or not p.exists():
        raise HTTPException(404, "No such sample")
    return finish(replay(json.loads(p.read_text(encoding="utf-8"))), client_id(request))


def replay(case: dict) -> dict:
    """Run the real engine on a saved case (log, PR files, base status), no GitHub calls."""
    found = find(case["log"], case["job_name"], case.get("failed_steps"))
    res = decide(found, case["files"], case.get("base_job_conclusion"), case.get("others"), case.get("siblings"))
    owner, repo = case["repo"].split("/")
    job = {"workflow": case["workflow"], "job": case["job_name"],
           "job_url": f"https://github.com/{case['repo']}/actions/runs/{case['run_id']}/job/{case['job_id']}",
           "failed_steps": case.get("failed_steps", []), "base_status": case.get("base_job_conclusion"),
           "others": case.get("others") or {}, "siblings": case.get("siblings") or {},
           "found": found, **res}
    return {"repo": case["repo"], "number": case["pr"], "title": case["pr_title"],
            "url": f"https://github.com/{case['repo']}/pull/{case['pr']}", "author": "",
            "base": case["base"], "head_sha": case["head_sha"][:8], "changed_files": case["files"],
            "runs_total": None, "runs_running": 0, "jobs": [job], "more_jobs": 0, "other_checks": [],
            "overall": job["verdict"], "replay": True}
