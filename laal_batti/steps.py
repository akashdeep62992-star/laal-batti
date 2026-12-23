"""What to do next, decided by code: commands to reproduce and fix locally."""
from __future__ import annotations

import shlex


def _q(s: str) -> str:
    return shlex.quote(s)


def commands(job: dict) -> list[str]:
    """Commands to run on your machine. Only built from things found in the log."""
    found = job.get("found") or {}
    cmds: list[str] = []
    files_by_tool: dict[str, list[str]] = {}
    for f in found.get("findings", []):
        if f["file"]:
            files_by_tool.setdefault(f["tool"], [])
            if f["file"] not in files_by_tool[f["tool"]]:
                files_by_tool[f["tool"]].append(f["file"])
    for f in found.get("findings", []):
        if f["tool"] == "pytest" and f["file"]:
            target = f["file"] + ("::" + f["test"] if f["test"] else "")
            cmds.append(f"python -m pytest {_q(target)} -x")
        elif f["tool"] == "sympy-test" and f["file"]:
            cmds.append(f"bin/test {_q(f['file'])} -k {_q(f['test'])}" if f["test"] else f"bin/test {_q(f['file'])}")
        elif f["tool"] == "unittest" and f["file"]:
            cmds.append(f"python -m unittest {_q(f['file'][:-3].replace('/', '.'))}")
    for tool, files in files_by_tool.items():
        fl = " ".join(_q(x) for x in files[:6])
        if tool in ("ruff", "ruff/flake8"):
            cmds.append(f"ruff check {fl} --fix" if tool == "ruff" else f"ruff check {fl}  # or: flake8 {fl}")
        elif tool == "black":
            cmds.append(f"black {fl}")
        elif tool == "prettier":
            cmds.append(f"npx prettier --write {fl}")
        elif tool == "eslint":
            cmds.append(f"npx eslint {fl} --fix")
        elif tool == "mypy":
            cmds.append(f"mypy {fl}")
        elif tool == "pyright":
            cmds.append(f"pyright {fl}")
        elif tool == "tsc":
            cmds.append("npx tsc --noEmit")
        elif tool in ("jest", "vitest"):
            cmds.append(f"npx {tool} {'run ' if tool == 'vitest' else ''}{fl}")
    for f in found.get("findings", []):
        if f.get("run"):
            cmds.append(f["run"] + "   # then commit the changed files")
    if any(f["tool"] == "pre-commit" for f in found.get("findings", [])):
        cmds.append("pre-commit run --all-files   # then commit the files it changed")
    out = []
    for c in cmds:
        if c not in out:
            out.append(c)
    return out[:6]


def advice(job: dict) -> list[str]:
    """Plain next steps for the verdict."""
    v = job["verdict"]
    found = job.get("found") or {}
    if v == "yours":
        return ["Run the commands below on your machine, fix, and push again."]
    if v == "elsewhere":
        return ["Re-run the failed job once. If it passes, it was flaky.",
                "If it fails again: run the failing test locally on main and on your branch. "
                "Fails only on your branch = your change; fails on both = not yours.",
                "Check whether other open PRs show the same failure."]
    if v == "rule":
        return [r["advice"] + "." for r in found.get("rules", [])[:2]] or ["Follow the project's contributing guide."]
    if v == "main":
        return ["Don't change your code for this. The same job is red on the base branch.",
                "Mention it in a PR comment, or wait for maintainers to fix main and then rebase or re-run."]
    if v in ("infra", "flaky"):
        return ["Re-run the failed job (Re-run failed jobs button, or ask a maintainer if you can't).",
                "If it fails again the same way, it is probably real: look at the error below."]
    return ["Open the job log and read the lines just before the first error."]
