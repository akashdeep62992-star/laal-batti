"""Add matrix-sibling info (same run, same job family) to saved cases. Info existed when the run finished."""
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from laal_batti import github as gh  # noqa: E402
from laal_batti.analyze import siblings  # noqa: E402

for p in sorted((ROOT / "data" / "raw").glob("*.json")):
    c = json.loads(p.read_text(encoding="utf-8"))
    if "siblings" in c:
        continue
    owner, repo = c["repo"].split("/")
    try:
        jobs = gh.all_jobs(owner, repo, c["run_id"])
    except gh.GitHubError as e:
        print("skip", p.stem, e)
        continue
    me = next((j for j in jobs if j["id"] == c["job_id"]), None)
    if not me:
        print("job missing", p.stem)
        continue
    # only attempts up to the failing one count (no future info)
    jobs = [j for j in jobs if j.get("run_attempt", 1) <= me.get("run_attempt", 1)]
    c["siblings"] = siblings(jobs, me)
    p.write_text(json.dumps(c, indent=1), encoding="utf-8")
    print(p.stem, c["siblings"])
