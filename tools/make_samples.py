"""Bundle a few real, labelled cases as offline demo samples (trimmed to the failing step).

Checks that each trimmed sample still gets the same verdict as the full log.
"""
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from laal_batti.logs import clean_line  # noqa: E402
from laal_batti.parse import failing_step, find  # noqa: E402
from laal_batti.verdict import decide  # noqa: E402

PICK = [  # (repo, pr, job name starts with)
    ("sympy/sympy", 31937, "Code Quality"),
    ("apache/superset", 48445, "unit-tests-required"),
    ("open-telemetry/opentelemetry-python-contrib", 5465, "misc / generate"),
    ("sympy/sympy", 31935, "Check Authors"),
    ("astropy/astropy", 21148, "milestone_checker"),
    ("apache/superset", 48411, "Build"),
    ("apache/airflow", 79330, "Source release"),
    ("matplotlib/matplotlib", 32705, "Python 3.12"),
    ("vitejs/vite", 23772, "Build&Test"),
]
KEEP = ["repo", "pr", "pr_title", "base", "head_sha", "workflow", "run_id", "job_id", "job_name",
        "failed_steps", "files", "base_job_conclusion", "others", "siblings"]


def trim(log: str) -> str:
    lines = log.splitlines()
    _, a, b = failing_step(log)
    region = lines[a:b]
    if len(region) > 1600:
        region = region[:40] + ["... (lines skipped) ..."] + region[-1500:]
    return "\n".join(clean_line(l) for l in region)


def main():
    out = ROOT / "data" / "samples"
    out.mkdir(parents=True, exist_ok=True)
    labels = json.loads((ROOT / "data" / "labels_dev.json").read_text(encoding="utf-8"))
    raws = {p.stem: json.loads(p.read_text(encoding="utf-8")) for p in (ROOT / "data" / "raw").glob("*.json")}
    for repo, pr, job in PICK:
        cid, c = next((k, v) for k, v in raws.items()
                      if v["repo"] == repo and v["pr"] == pr and v["job_name"].startswith(job))
        full = decide(find(c["log"], c["job_name"]), c["files"], c.get("base_job_conclusion"), c.get("others"),
                      c.get("siblings"))
        s = {k: c.get(k) for k in KEEP}
        s["log"] = trim(c["log"])
        s["label"] = labels.get(cid, {}).get("label")
        s["label_note"] = labels.get(cid, {}).get("note", "")
        small = decide(find(s["log"], s["job_name"]), s["files"], s.get("base_job_conclusion"), s.get("others"),
                       s.get("siblings"))
        assert small["verdict"] == full["verdict"], (cid, full["verdict"], small["verdict"])
        name = f"{repo.split('/')[1]}-{pr}"
        (out / f"{name}.json").write_text(json.dumps(s, indent=1), encoding="utf-8")
        print(f"{name}: {full['verdict']} (label {s['label']}), {len(s['log'].splitlines())} log lines")


if __name__ == "__main__":
    main()
