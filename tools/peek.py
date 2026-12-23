"""Run the engine on saved raw cases and print a one-line summary of each (for development)."""
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from laal_batti.parse import find  # noqa: E402
from laal_batti.verdict import decide  # noqa: E402

RAW = pathlib.Path(__file__).resolve().parents[1] / "data" / "raw"
pick = sys.argv[1:]
for p in sorted(RAW.glob("*.json")):
    c = json.loads(p.read_text(encoding="utf-8"))
    if pick and not any(k in (p.stem, str(c["pr"])) for k in pick if k != "-v"):
        continue
    f = find(c["log"], c["job_name"], c.get("failed_steps"))
    d = decide(f, c["files"], c.get("base_job_conclusion"))
    print(f"{c['repo']}#{c['pr']} | {c['job_name'][:40]} | base={c.get('base_job_conclusion')} "
          f"rerun={c.get('rerun_conclusion')} -> {d['verdict']} ({d['confidence']})")
    print("   step:", f["step"][:90])
    for x in f["findings"][:3]:
        print("   F:", x["kind"], x["tool"], x["file"], x["line"], x["test"][:40], "|", x["message"][:80])
    print("   exc:", f["exception"][:100], "| rules:", [r["rule"] for r in f["rules"]],
          "| infra:", [i["infra"] for i in f["infra"]], "| deps:", f["deps"][:60])
    print("   why:", d["reasons"][0][:160])
    if "-v" in sys.argv:
        print(f["excerpt"][-1500:])
