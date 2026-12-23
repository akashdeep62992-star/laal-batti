"""Score Laal Batti against hand labels on real failed CI jobs.

Labels (data/labels.json, made blind to the engine):
  PR   - the pull request caused it (fix your code)
  NOT  - not the PR's fault (broken on main, machine/network hiccup, flaky)
  RULE - a project rule/process check (changelog, authors, title, sign-off...)
  UNSURE - the labeller could not tell; left out of the score

Baseline: what a new contributor assumes - "CI is red, so it's my fault" (always PR).
Run: python tools/backtest.py  -> prints a table and writes docs/backtest.md
"""
from __future__ import annotations

import json
import pathlib
import sys
from collections import Counter

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from laal_batti.parse import find  # noqa: E402
from laal_batti.verdict import decide  # noqa: E402

GROUP = {"yours": "PR", "elsewhere": "UNKNOWN", "main": "NOT", "infra": "NOT", "flaky": "NOT", "rule": "RULE",
         "unknown": "UNKNOWN"}


def run(label_file="labels.json"):
    labels = json.loads((ROOT / "data" / label_file).read_text(encoding="utf-8"))
    rows = []
    for cid, lab in sorted(labels.items()):
        p = ROOT / "data" / "raw" / f"{cid}.json"
        if not p.exists() or lab["label"] == "UNSURE":
            continue
        c = json.loads(p.read_text(encoding="utf-8"))
        f = find(c["log"], c["job_name"], c.get("failed_steps"))
        d = decide(f, c["files"], c.get("base_job_conclusion"), c.get("others"), c.get("siblings"))
        rows.append({"id": cid, "repo": c["repo"], "pr": c["pr"], "job": c["job_name"], "truth": lab["label"],
                     "got": GROUP[d["verdict"]], "verdict": d["verdict"], "conf": d["confidence"],
                     "note": lab.get("note", "")})
    return rows


def report(rows):
    n = len(rows)
    ours = sum(r["got"] == r["truth"] for r in rows)
    base = sum(r["truth"] == "PR" for r in rows)
    unknown = sum(r["got"] == "UNKNOWN" for r in rows)
    committed = [r for r in rows if r["got"] != "UNKNOWN"]
    right_when_sure = sum(r["got"] == r["truth"] for r in committed)
    # the costly mistake: telling someone "not your fault" when it was their PR
    false_clear = sum(r["truth"] == "PR" and r["got"] == "NOT" for r in rows)
    not_cases = [r for r in rows if r["truth"] in ("NOT", "RULE")]
    caught = sum(r["got"] == r["truth"] for r in not_cases)
    by_truth = Counter(r["truth"] for r in rows)
    lines = [
        f"Real failed CI jobs scored: {n} (from {len({r['repo'] for r in rows})} public repos)",
        f"Labels: {dict(by_truth)}",
        "",
        "| | Correct | Accuracy |",
        "|---|---|---|",
        f"| Baseline: \"red CI = my fault\" | {base}/{n} | {base / n:.0%} |",
        f"| Laal Batti | {ours}/{n} | {ours / n:.0%} |",
        "",
        f"- Not-your-fault and project-rule cases recognised: {caught}/{len(not_cases)} (the baseline gets 0).",
        f"- Told \"not your fault\" when it really was the PR: {false_clear}.",
        f"- Said \"unclear\" instead of guessing: {unknown}/{n}.",
        f"- **When it gives a verdict, it is right {right_when_sure}/{len(committed)} = "
        f"{right_when_sure / max(1, len(committed)):.0%}.** (Baseline when it gives a verdict: always, {base / n:.0%}.)",
        "",
        "| Repo | PR | Job | Label | Laal Batti | Note |",
        "|---|---|---|---|---|---|",
    ]
    for r in rows:
        mark = "ok" if r["got"] == r["truth"] else "**miss**"
        lines.append(f"| {r['repo']} | #{r['pr']} | {r['job'][:40]} | {r['truth']} | {r['verdict']} ({mark}) | "
                     f"{r['note'][:90].replace('|', '/')} |")
    return "\n".join(lines)


if __name__ == "__main__":
    lf = next((a.split("=", 1)[1] for a in sys.argv if a.startswith("--labels=")), "labels.json")
    out = next((a.split("=", 1)[1] for a in sys.argv if a.startswith("--out=")), "backtest.md")
    rows = run(lf)
    text = report(rows)
    print(text if "-v" in sys.argv else "\n".join(text.splitlines()[:12]))
    if "-v" not in sys.argv:
        for r in rows:
            if r["got"] != r["truth"]:
                print(f"MISS {r['id']} | {r['job'][:40]} | truth={r['truth']} got={r['verdict']} | {r['note'][:100]}")
    (ROOT / "docs").mkdir(exist_ok=True)
    (ROOT / "docs" / out).write_text(f"# Backtest on real failed CI jobs ({lf})\n\n" + text + "\n", encoding="utf-8")
