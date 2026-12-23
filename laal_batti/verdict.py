"""Decide whose problem a red CI job is. Plain rules, no AI.

Verdicts:
  yours    - the failure points at files this PR changed (fix your code)
  rule     - a project rule check failed (changelog, authors, title, DCO...)
  main     - the same job is already failing on the base branch (not your fault)
  infra    - the CI machine or an outside service failed (re-run it)
  flaky    - looks random (timeouts etc.) in code you did not touch (re-run it)
  elsewhere - it fails in code you did not touch and main is not known to be red:
              could be your change or not; we say so instead of guessing
  unknown  - not enough signal
"""
from __future__ import annotations

import posixpath
import re

TITLES = {
    "yours": "Your change broke this",
    "rule": "A project rule, not a bug",
    "main": "Not your fault: already broken for everyone",
    "infra": "Not your fault: CI hiccup",
    "flaky": "Probably flaky: re-run first",
    "elsewhere": "Unclear: fails in code you didn't touch",
    "unknown": "Could not tell: read the log",
}
LIGHT = {"yours": "red", "elsewhere": "grey", "rule": "amber", "main": "green", "infra": "green",
         "flaky": "green", "unknown": "grey"}


def _stem(path: str) -> str:
    base = posixpath.basename(path)
    for pre in ("test_", "tests_"):
        if base.startswith(pre):
            base = base[len(pre):]
    for suf in ("_test.py", ".test.ts", ".test.js", ".spec.ts", ".spec.js", ".test.tsx", ".spec.tsx"):
        if base.endswith(suf):
            base = base[: -len(suf)] + "." + suf.rsplit(".", 1)[1]
    return base.rsplit(".", 1)[0].lower()


def touches(path: str, changed: list[str]) -> str:
    """Return the changed file this path relates to, or ''.

    Exact match, or path suffix match (logs often show shorter paths),
    or a test file whose module stem matches a changed file (test_foo.py <-> foo.py).
    """
    if not path:
        return ""
    p = path.lstrip("./")
    for c in changed:
        if c == p or c.endswith("/" + p) or p.endswith("/" + c):
            return c
    stem = _stem(p)
    if stem and stem not in ("__init__", "conftest", "index", "utils", "util", "test", "tests", "main"):
        for c in changed:
            if _stem(c) == stem:
                return c
    return ""


NOISE = re.compile(r"^(SKIPPED|XPASS|XFAIL|PASSED|ok\b|\[command\]|hint:|[\d.]+s (?:call|setup|teardown)\b|"
                   r"[\w./-]+(?:::\S+)?: \d+ warnings?$|[\w./-]+::\S+ PASSED)")
MODULE = re.compile(r"(?:module|No module named|from|import|cannot import name \S+ from) '?\"?([a-zA-Z_][\w]*(?:\.[a-zA-Z_]\w*)+)")


def mentions(lines: list[str], changed: list[str]) -> list[dict]:
    """Changed files named in the failing step's last lines (paths, 'dir: file' pairs, dotted modules)."""
    out: list[dict] = []
    seen = set()
    for c in changed:
        parts = c.split("/")
        forms = {c}
        if len(parts) >= 2:
            forms.add("/".join(parts[-2:]))
            forms.add(f"{parts[-2]}: {parts[-1]}")
        dotted = c[:-3].replace("/", ".") if c.endswith(".py") else ""
        for line in lines:
            hit = next((f for f in forms if f in line), None)
            if not hit and dotted:
                for m in MODULE.finditer(line):
                    mod = m.group(1)
                    if mod.count(".") >= 2 and (dotted.endswith(mod) or dotted.endswith(mod + ".__init__")):
                        hit = mod
                        break
            if hit and c not in seen:
                seen.add(c)
                out.append({"file": c, "line": 0, "evidence": line.strip()[:200]})
                break
    return out


def decide(found: dict, changed: list[str], base_status: str | None, others: dict | None = None,
           sib: dict | None = None) -> dict:
    """found: output of parse.find; changed: files in the PR; base_status: same job on base branch;
    others: {"checked": n, "failing": k} for the same job on other recent PRs (optional)."""
    reasons: list[str] = []
    hits: list[dict] = []
    for f in found["findings"]:
        c = touches(f["file"], changed)
        if c:
            hits.append({**f, "changed_file": c})
    frame_hits = []
    for path, line in found["frames"] + found["node_frames"]:
        # stack frames must be in a changed file itself (no test<->module guessing)
        if any(c == path or path.endswith("/" + c) or c.endswith("/" + path) for c in changed):
            frame_hits.append({"file": path, "line": line})
    code_findings = [f for f in found["findings"] if f["kind"] in ("test", "lint", "type", "format", "docs", "coverage")]
    generated = [f for f in found["findings"] if f["kind"] == "generated"]
    useful = [l for l in found.get("tail", []) if not NOISE.match(l.strip())]
    named = [m for m in mentions(useful + [found.get("exception", "")], changed)
             if m["file"] not in {h["changed_file"] for h in hits} and m["file"] not in {h["file"] for h in frame_hits}]
    others = others or {}
    others_red = others.get("checked", 0) >= 2 and others.get("failing", 0) >= 2

    # 1. infra signals with no code finding -> machine problem
    if found["infra"] and not code_findings and not found["exception"].startswith("AssertionError"):
        i = found["infra"][0]
        reasons.append(f"{i['what']}: \"{i['evidence']}\"")
        if base_status == "failure":
            reasons.append("The same job also fails on the base branch.")
        return _out("infra", "high", reasons, hits, frame_hits, found)

    # 2. project rule checks (only when no code findings, or the step itself is a rule check)
    if found["rules"] and not code_findings:
        r = found["rules"][0]
        reasons.append(f"{r['advice']}. The log says: \"{r['evidence']}\"")
        return _out("rule", "high", reasons, hits, frame_hits, found)

    # main already red and the only link to the PR is a test<->module name guess: not your fault
    exact = [h for h in hits if h["file"] == h["changed_file"] or h["changed_file"].endswith("/" + h["file"])
             or h["file"].endswith("/" + h["changed_file"])]
    if base_status == "failure" and hits and not exact and not frame_hits and not named:
        reasons.append("The same job was already red on the base branch, and the failing tests are not in files "
                       "your PR changed (only a similar name).")
        return _out("main", "medium", reasons, hits, frame_hits, found)

    # 3. failure points at files you changed
    if hits or frame_hits or named:
        frame_hits = frame_hits + [{"file": m["file"], "line": 0} for m in named]
        names = sorted({h["changed_file"] for h in hits} | {h["file"] for h in frame_hits})
        reasons.append("The failure points at file(s) your PR changed: " + ", ".join(names[:5]))
        if named and not hits:
            reasons.append(f"The error text names it: \"{named[0]['evidence']}\"")
        if base_status == "failure":
            reasons.append("Note: this job is also red on the base branch, so some failures may not be yours.")
            return _out("yours", "medium", reasons, hits, frame_hits, found)
        return _out("yours", "high" if base_status == "success" else "medium", reasons, hits, frame_hits, found)

    if generated and base_status != "failure" and not others_red:
        g = generated[0]
        reasons.append("Files generated from your change are out of date. The log says: \"" + g["message"] + "\"")
        return _out("yours", "medium", reasons, hits, frame_hits, found)

    # 4. same job red on base branch -> not your fault
    if base_status == "failure":
        reasons.append("The same job failed on the base branch before your PR ran, and the failure "
                       "is in files your PR did not touch.")
        return _out("main", "high", reasons, hits, frame_hits, found)

    if base_status is None and others_red:
        reasons.append(f"The same job is also red on {others['failing']} of {others['checked']} other recent PRs, "
                       "and the failure is in files your PR did not touch.")
        return _out("main", "medium", reasons, hits, frame_hits, found)

    if found["deps"]:
        reasons.append(f"Installing dependencies failed: \"{found['deps']}\"")
        dep_files = [c for c in changed if posixpath.basename(c) in DEP_FILES or "requirements" in posixpath.basename(c)]
        if dep_files and base_status != "failure" and not others_red:
            reasons.append("Your PR changed dependency files: " + ", ".join(dep_files[:4]))
            return _out("yours", "medium", reasons, hits, frame_hits, found)
        if base_status == "success":
            reasons.append("The base branch installs fine, so check dependency files your PR changed.")
            dep_files = [c for c in changed if posixpath.basename(c) in DEP_FILES]
            if dep_files:
                reasons.append("You changed: " + ", ".join(dep_files))
                return _out("yours", "medium", reasons, hits, frame_hits, found)
        return _out("infra", "medium", reasons, hits, frame_hits, found)

    if found.get("prerelease_job") and code_findings:
        reasons.append("This job tests against pre-release / nightly versions of dependencies, and the failure is in "
                       "code your PR did not touch: most likely an upstream change, not yours.")
        return _out("main", "medium", reasons, hits, frame_hits, found)

    sib = sib or {}
    if sib.get("earlier_attempt_passed"):
        reasons.append("This same job passed in an earlier attempt on the same commit, so it is flaky, "
                       "and the failure is in code your PR did not touch.")
        return _out("flaky", "high", reasons, hits, frame_hits, found)
    if sib.get("total", 0) >= 3 and sib.get("failed", 0) == 1 and code_findings:
        reasons.append(f"Only this one of {sib['total']} versions of the job (other OS/Python/Node) failed, "
                       "and the failure is in code your PR did not touch: likely flaky or platform-specific.")
        return _out("flaky", "medium", reasons, hits, frame_hits, found)

    if found["flaky_hint"] and code_findings:
        if "mark.flaky" in found["flaky_hint"] or "@flaky" in found["flaky_hint"]:
            reasons.append("The failing test is in code your PR did not touch, and the project itself marks it "
                           f"as flaky: \"{found['flaky_hint']}\"")
        else:
            reasons.append(f"Failure is in code your PR did not touch and looks timing-related: \"{found['flaky_hint']}\"")
        return _out("flaky", "medium", reasons, hits, frame_hits, found)

    if code_findings:
        where = sorted({f["file"] for f in code_findings if f["file"]})
        reasons.append("Fails in code your PR did not change" + (": " + ", ".join(where[:4]) if where else "") + ".")
        if base_status == "success":
            reasons.append("The same job passed on the base branch, but in our tests that alone was a coin flip, "
                           "so we don't guess.")
        return _out("elsewhere", "low", reasons, hits, frame_hits, found)

    if found["infra"]:
        i = found["infra"][0]
        reasons.append(f"{i['what']}: \"{i['evidence']}\"")
        return _out("infra", "medium", reasons, hits, frame_hits, found)

    if found["rules"]:
        r = found["rules"][0]
        reasons.append(f"{r['advice']}. The log says: \"{r['evidence']}\"")
        return _out("rule", "medium", reasons, hits, frame_hits, found)

    reasons.append("No known error pattern found in the failing step.")
    return _out("unknown", "low", reasons, hits, frame_hits, found)


DEP_FILES = {"requirements.txt", "pyproject.toml", "setup.py", "setup.cfg", "package.json",
             "package-lock.json", "pnpm-lock.yaml", "yarn.lock", "poetry.lock", "uv.lock", "environment.yml"}


def _out(verdict, confidence, reasons, hits, frame_hits, found):
    return {
        "verdict": verdict,
        "title": TITLES[verdict],
        "light": LIGHT[verdict],
        "confidence": confidence,
        "reasons": reasons,
        "hits": hits[:10],
        "frame_hits": frame_hits[:10],
    }
