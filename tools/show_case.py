"""Print one saved case for a human/agent labeller. Shows NO engine output, on purpose.

python tools/show_case.py <case id>      # one case
python tools/show_case.py --list         # ids + repo + job
"""
import json
import pathlib
import re
import sys

RAW = pathlib.Path(__file__).resolve().parents[1] / "data" / "raw"
ERR = re.compile(r"(error|Error|FAIL|Failed|Traceback|AssertionError|✕|×|exit code|not found|missing|must|should)")


def show(cid: str) -> None:
    c = json.loads((RAW / f"{cid}.json").read_text(encoding="utf-8"))
    print(f"CASE {cid}\nrepo: {c['repo']}  PR #{c['pr']}: {c['pr_title']}  (state {c['pr_state']}, merged {c['merged']})")
    print(f"PR url: https://github.com/{c['repo']}/pull/{c['pr']}")
    print(f"failed commit: {c['head_sha']}   PR head now: {c['pr_head_now']}")
    print(f"workflow: {c['workflow']}   job: {c['job_name']}   failed steps: {c['failed_steps']}")
    print(f"job url: https://github.com/{c['repo']}/actions/runs/{c['run_id']}/job/{c['job_id']}")
    print(f"same job on base branch just before: {c.get('base_job_conclusion')}")
    print(f"same job on other recent PRs: {c.get('others')}")
    print(f"re-run of this same commit: {c.get('rerun_conclusion')}")
    print(f"files changed ({len(c['files'])}): {c['files'][:40]}")
    lines = c["log"].splitlines()
    errs = [i for i, l in enumerate(lines) if l.startswith("##[error]")]
    end = errs[-1] if errs else len(lines)
    start = max(0, end - 120)
    print("\n--- error-looking lines in the whole log (first 40) ---")
    shown = 0
    for i, l in enumerate(lines):
        if ERR.search(l) and shown < 40:
            print(f"{i}: {l[:220]}")
            shown += 1
    print(f"\n--- last 120 lines before the final ##[error] (lines {start}-{end}) ---")
    for l in lines[start:end + 1]:
        print(l[:220])


if __name__ == "__main__":
    if sys.argv[1:] == ["--list"]:
        for p in sorted(RAW.glob("*.json")):
            c = json.loads(p.read_text(encoding="utf-8"))
            print(p.stem, "|", c["repo"], "|", c["job_name"][:60])
    else:
        for cid in sys.argv[1:]:
            show(cid)
            print("\n" + "=" * 100 + "\n")
