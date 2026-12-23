"""Find what failed in a cleaned CI log.

Each finding is a dict: kind, tool, file, line, test, message.
kind is one of: test, lint, type, format, rule, infra, build.
Nothing here uses AI: it is plain pattern matching, so it can be tested.
"""
from __future__ import annotations

import re

from .logs import steps

# ---------- tests ----------
PYTEST_FAILED = re.compile(r"^(?:FAILED|ERROR) ([\w./-]+\.py)(?:::([\w\[\]./:, =-]+?))?(?: - (.*))?$")
PY_FRAME = re.compile(r'File "([^"]+\.py)", line (\d+)')
PY_EXC = re.compile(r"^(?:E\s+)?((?:[A-Za-z_][\w.]*)?(?:Error|Exception|Failure|Interrupt|Warning)):? ?(.*)$")
SYMPY_FAIL = re.compile(r"^_{5,} ([\w/.-]+\.py):(test_\w+) _{5,}$")
UNITTEST_FAIL = re.compile(r"^(?:FAIL|ERROR): (test\w*) \(([\w.]+)\)")
JEST_FAIL = re.compile(r"^\s*FAIL\s+([\w./@-]+\.(?:[jt]sx?|mjs|cjs|vue))")
VITEST_FAIL = re.compile(r"^\s*(?:FAIL|×|✗)\s+([\w./@-]+\.(?:[jt]sx?|mjs|cjs))\s*(?:>\s*(.*))?")
JEST_TEST = re.compile(r"^\s*● (.+)$")
MOCHA_FAIL = re.compile(r"^\s*\d+\) (.+)$")
MOCHA_COUNT = re.compile(r"^\s*(\d+) failing")
NODE_FRAME = re.compile(r"at .*?\(?((?:/[^\s:()]+)|(?:[\w.-]+/[^\s:()]+)):(\d+):\d+\)?")

# ---------- lint / types / format ----------
RUFF_FLAKE = re.compile(r"^([\w./-]+\.pyi?):(\d+):(\d+): ([A-Z]{1,4}\d{2,4})\b:? ?(.*)$")
RUFF_NEW = re.compile(r"^\s*-->\s*([\w./-]+\.pyi?):(\d+):(\d+)")
RUFF_NEW_CODE = re.compile(r"^([A-Z]{1,4}\d{2,4}) (.*)$")
MYPY = re.compile(r"^([\w./-]+\.pyi?):(\d+):(?:\d+:)? error: (.*?)(?:\s+\[([\w-]+)\])?$")
PYRIGHT = re.compile(r"^\s*(/[^\s:]+\.pyi?):(\d+):\d+ - error: (.*)$")
TSC = re.compile(r"^([\w./@-]+\.tsx?)\((\d+),\d+\): error (TS\d+): (.*)$")
TSC2 = re.compile(r"^([\w./@-]+\.tsx?):(\d+):\d+ - error (TS\d+): (.*)$")
ESLINT_FILE = re.compile(r"^(/[^\s]+\.(?:[jt]sx?|mjs|cjs|vue))$")
ESLINT_ROW = re.compile(r"^\s+(\d+):\d+\s+error\s+(.*?)\s{2,}([\w@/-]+)$")
BLACK = re.compile(r"^would reformat ([\w./-]+\.pyi?)")
PRETTIER = re.compile(r"^\[warn\] ([\w./@-]+\.\w+)$")
PRECOMMIT_HOOK = re.compile(r"^(.+?)\.{3,}(?:\([^)]*\))?Failed$")
PRECOMMIT_MOD = re.compile(r"^- files were modified by this hook")
DIFF_FILE = re.compile(r"^(?:\+\+\+|---) (?:a/|b/)?([\w./-]+\.\w+)")

# ---------- project rules ----------
RULES = [
    (re.compile(r"(news ?fragment|towncrier|newsfragments/|changelog entry|CHANGELOG|changes/\d+|release ?note)", re.I),
     "changelog", "Add the change-log / news entry this project asks for"),
    (re.compile(r"(\.mailmap|AUTHORS|mailmap_check|not (?:found|listed) in .*authors)", re.I),
     "authors", "Add your name and email to the project's authors / .mailmap file"),
    (re.compile(r"(\bDCO\b|Signed-off-by)", re.I), "dco", "Sign your commits: git commit --amend -s, then force-push"),
    (re.compile(r"(\bCLA\b|contributor license agreement)", re.I), "cla", "Sign the project's CLA (link is in the PR checks)"),
    (re.compile(r"(semantic(?:-| )pull(?:-| )request|PR title|conventional commit|title must|does not match the pattern)", re.I),
     "title", "Rename the PR title to the format the project wants"),
    (re.compile(r"(missing (?:required )?label|label(?:s)? (?:is|are) required|needs a label)", re.I),
     "label", "A maintainer label is missing; ask a maintainer or add it"),
    (re.compile(r"(PR description|pull request body|issue reference|Fixes #|linked issue)", re.I),
     "description", "Fill the PR description the way the template asks"),
]

# ---------- infra (not your code) ----------
INFRA = [
    (re.compile(r"(Could not resolve host|Temporary failure in name resolution|Connection (?:reset|refused|timed out)|"
                r"ReadTimeoutError|RemoteDisconnected|ECONNRESET|ETIMEDOUT|EAI_AGAIN|socket hang up|SSL: |"
                r"IOException: Downloading from|Could not (?:GET|HEAD|download) |java\.net\.(?:Socket|Connect|UnknownHost)|"
                r"fatal: unable to access|error: RPC failed|The remote end hung up)", re.I),
     "network", "A network call failed on the CI machine"),
    (re.compile(r"(rate limit|toomanyrequests|429 Too Many Requests|API rate limit exceeded|HTTP Error 50[234]|"
                r"\b50[234] (?:Bad Gateway|Service Unavailable|Gateway Time-?out))", re.I),
     "service", "An outside service was down or rate-limited"),
    (re.compile(r"(lost communication with the server|runner has received a shutdown signal|No space left on device|"
                r"exceeded the maximum execution time|The operation was canceled|Killed\s*$|out of memory|"
                r"MemoryError|exit code 137)", re.I),
     "runner", "The CI machine stopped, ran out of space or memory, or timed out"),
    (re.compile(r"(Codecov: Failed|codecov.*(?:error|failed)|Error uploading to codecov|Token required)", re.I),
     "coverage-upload", "The coverage upload service failed"),
]

DEPS = re.compile(r"(ResolutionImpossible|No matching distribution found|Could not find a version that satisfies|"
                  r"npm ERR! (?:code )?ERESOLVE|ERR_PNPM_|yarn.*(?:error|Couldn't find)|pip.*conflict|"
                  r"ModuleNotFoundError: No module named)", re.I)

FLAKY_HINT = re.compile(r"(Failed: Timeout|TimeoutError|timed out after|Timed out waiting|\bflaky\b|"
                        r"xdist.*crash|worker '?\w+'? crashed|node down|Flaky test|exceeded timeout of \d+ ?ms)", re.I)

LINT_STEP = re.compile(r"(lint|ruff|flake8|pylint|eslint|black|prettier|pre-commit|prek|format|isort|style|codespell)", re.I)
TYPE_STEP = re.compile(r"(mypy|pyright|tsc|type ?check|typing)", re.I)
DOCS_STEP = re.compile(r"(sphinx|docs?\b|mkdocs|documentation)", re.I)


def _norm(path: str) -> str:
    """Make CI paths relative to the repo: /home/runner/work/x/x/a/b.py -> a/b.py"""
    path = path.replace("\\", "/")
    m = re.search(r"/home/runner/work/[^/]+/[^/]+/(.+)$", path) or re.search(r"/(?:__w|work)/[^/]+/[^/]+/(.+)$", path)
    if m:
        path = m.group(1)
    if "/site-packages/" in path or path.startswith("/usr/") or "/hostedtoolcache/" in path:
        return ""
    return path.lstrip("./")


def failing_step(log: str) -> tuple[str, int, int]:
    """The step that ended with ##[error], else the last step."""
    lines = log.splitlines()
    parts = steps(log)
    for cmd, a, b in parts:
        if any(l.startswith("##[error]") for l in lines[a:b]):
            return cmd, a, b
    if parts:
        return parts[-1]
    return "", 0, len(lines)


def find(log: str, job_name: str = "", failed_steps: list[str] | None = None) -> dict:
    lines = log.splitlines()
    cmd, a, b = failing_step(log)
    region = lines[a:b] if b > a else lines
    for k, l in enumerate(region):
        if l.startswith("Post job cleanup."):
            region = region[:k]
            break
    text = "\n".join(region)
    tail = "\n".join([job_name, cmd] + [l for l in region if l.startswith("##[error]")] + region[-40:])
    findings: list[dict] = []

    def add(kind, tool, file="", line=0, test="", message=""):
        file = _norm(file) if file else ""
        item = {"kind": kind, "tool": tool, "file": file, "line": int(line or 0),
                "test": test, "message": (message or "").strip()[:300]}
        if item not in findings:
            findings.append(item)

    eslint_file = ""
    ruff_code = ""
    for i, l in enumerate(region):
        s = l.strip()
        if m := PYTEST_FAILED.match(s):
            add("test", "pytest", m.group(1), 0, m.group(2) or "", m.group(3) or "")
        elif m := SYMPY_FAIL.match(s):
            add("test", "sympy-test", m.group(1), 0, m.group(2))
        elif m := UNITTEST_FAIL.match(s):
            add("test", "unittest", m.group(2).replace(".", "/") + ".py", 0, m.group(1))
        elif m := JEST_FAIL.match(l):
            add("test", "jest", m.group(1))
        elif m := VITEST_FAIL.match(l):
            add("test", "vitest", m.group(1), 0, m.group(2) or "")
        elif m := RUFF_FLAKE.match(s):
            add("lint", "ruff/flake8", m.group(1), m.group(2), "", f"{m.group(4)} {m.group(5)}")
        elif m := RUFF_NEW_CODE.match(s):
            ruff_code = s
        elif (m := RUFF_NEW.match(l)) and ruff_code:
            add("lint", "ruff", m.group(1), m.group(2), "", ruff_code)
            ruff_code = ""
        elif m := MYPY.match(s):
            add("type", "mypy", m.group(1), m.group(2), "", m.group(3))
        elif m := PYRIGHT.match(l):
            add("type", "pyright", m.group(1), m.group(2), "", m.group(3))
        elif m := TSC.match(s) or TSC2.match(s):
            add("type", "tsc", m.group(1), m.group(2), "", f"{m.group(3)} {m.group(4)}")
        elif m := ESLINT_FILE.match(s):
            eslint_file = m.group(1)
        elif (m := ESLINT_ROW.match(l)) and eslint_file:
            add("lint", "eslint", eslint_file, m.group(1), "", f"{m.group(2)} ({m.group(3)})")
        elif m := BLACK.match(s):
            add("format", "black", m.group(1))
        elif m := PRETTIER.match(s):
            if not s.startswith("[warn] Code style issues"):
                add("format", "prettier", m.group(1))
        elif m := PRECOMMIT_HOOK.match(s):
            add("lint", "pre-commit", "", 0, "", f"hook failed: {m.group(1).strip()}")

    # pre-commit "files were modified": the diff after it names the files
    if any(PRECOMMIT_MOD.match(l.strip()) for l in region):
        for l in region:
            if m := DIFF_FILE.match(l.strip()):
                add("format", "pre-commit", m.group(1), 0, "", "this file was reformatted by a hook")

    # Python tracebacks: last exception + frames inside the repo
    frames = [(_norm(m.group(1)), int(m.group(2))) for l in region for m in [PY_FRAME.search(l)] if m]
    frames = [f for f in frames if f[0]]
    exc = ""
    for l in region:
        if m := PY_EXC.match(l.strip()):
            if not m.group(1).endswith("Warning"):
                exc = f"{m.group(1)}: {m.group(2)}".strip(": ")
    node_frames = [(_norm(m.group(1)), int(m.group(2))) for l in region for m in [NODE_FRAME.search(l)] if m]
    node_frames = [f for f in node_frames if f[0] and "node_modules" not in f[0] and not f[0].startswith("node:")]

    rules = []
    for rx, code, advice in RULES:
        if m := rx.search(tail):
            body_hit = _line_of([l for l in region if not l.startswith("##[")], rx)
            rules.append({"rule": code, "advice": advice, "evidence": body_hit or first_message(region)})
    infra = []
    for rx, code, what in INFRA:
        if rx.search(text):
            infra.append({"infra": code, "what": what, "evidence": _line_of(region, rx)})
    deps = _line_of(region, DEPS) if DEPS.search(text) else ""
    body = [l for l in region if not l.startswith("##[group]Run") and "--timeout" not in l]
    flaky = _line_of(body, FLAKY_HINT)

    step_kind = ("lint" if LINT_STEP.search(cmd + " " + job_name) else
                 "type" if TYPE_STEP.search(cmd + " " + job_name) else
                 "docs" if DOCS_STEP.search(cmd + " " + job_name) else "")

    return {
        "step": cmd[:200],
        "step_kind": step_kind,
        "findings": findings[:40],
        "frames": _dedupe(frames)[-12:],
        "node_frames": _dedupe(node_frames)[-12:],
        "exception": exc[:300],
        "rules": rules,
        "infra": infra,
        "deps": deps,
        "flaky_hint": flaky,
        "error_lines": [l for l in region if l.startswith("##[error]")][:5],
        "tail": [l[:400] for l in region[-150:] if not l.startswith("##[group]Run ")],
        "excerpt": excerpt(region),
    }


def first_message(region: list[str]) -> str:
    """First real output line of the step (after the command/env header)."""
    ends = [i for i, l in enumerate(region) if l.startswith("##[endgroup]")]
    start = ends[0] + 1 if ends else 1
    for l in region[start:]:
        if l.strip() and not l.startswith("##["):
            return l.strip()[:240]
    return ""


def _line_of(region: list[str], rx: re.Pattern) -> str:
    for l in region:
        if rx.search(l):
            return l.strip()[:240]
    return ""


def _dedupe(items):
    out = []
    for x in items:
        if x not in out:
            out.append(x)
    return out


def excerpt(region: list[str], limit: int = 60) -> str:
    """The most useful ~60 lines: around the first error, else the tail."""
    keys = [i for i, l in enumerate(region)
            if re.search(r"(Traceback|^FAILED|^E\s{2,}|error[:\s]|Error:|● |✕|×|Failed$|would reformat|failing)", l.strip())]
    if keys:
        start = max(0, keys[0] - 5)
        chunk = region[start:start + limit]
    else:
        chunk = region[-limit:]
    return "\n".join(l[:300] for l in chunk)
