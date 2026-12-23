"""Find what failed in a cleaned CI log.

Each finding is a dict: kind, tool, file, line, test, message.
kind is one of: test, lint, type, format, rule, infra, build.
Nothing here uses AI: it is plain pattern matching, so it can be tested.
"""
from __future__ import annotations

import re

from .logs import steps

NOISE = re.compile(r"^(SKIPPED|XPASS|XFAIL|PASSED|ok\b|\[command\]|hint:|shell: |env:$)")
ANNOT = re.compile(r"^##\[(?:error|warning)\]")  # GitHub annotation prefix on tool output

# ---------- tests ----------
PYTEST_FAILED = re.compile(r"^(?:FAILED|ERROR) ([\w./-]+\.py)(?:::([\w\[\]./:, =-]+?))?(?: - (.*))?$")
PY_FRAME = re.compile(r'File "([^"]+\.py)", line (\d+)')
PY_EXC = re.compile(r"^(?:E\s+)?((?:[A-Za-z_][\w.]*)?(?:Error|Exception|Failure|Interrupt|Warning)):? ?(.*)$")
SYMPY_FAIL = re.compile(r"^_{5,} ([\w/.-]+\.py):(test_\w+) _{5,}$")
UNITTEST_FAIL = re.compile(r"^(?:FAIL|ERROR): (test\w*) \(([\w.]+)\)")
JEST_FAIL = re.compile(r"^\s*FAIL\s+([\w./@-]+\.(?:[jt]sx?|mjs|cjs|vue))")
VITEST_FAIL = re.compile(r"^\s*(?:FAIL|×|✗)\s+(?:\S+\s+)?([\w./@-]+\.(?:[jt]sx?|mjs|cjs))\s*(?:>\s*(.*))?")
VITEST_FRAME = re.compile(r"❯ ([\w./@-]+\.(?:[jt]sx?|mjs|cjs|vue)):(\d+):\d+")
JEST_TEST = re.compile(r"^\s*● (.+)$")
MOCHA_FAIL = re.compile(r"^\s*\d+\) (.+)$")
MOCHA_COUNT = re.compile(r"^\s*(\d+) failing")
RICH_ROW = re.compile(r"^│\s+([\w./-]+\.py)\s+│\s+(\S[^│]*?)\s+│\s+(\d*)\s+│\s+(\d*)\s+│\s+([^│]*?)\s*│$")
NODE_FRAME = re.compile(r"at .*?\(?((?:/[^\s:()]+)|(?:[\w.-]+/[^\s:()]+)):(\d+):\d+\)?")

# ---------- lint / types / format ----------
SPHINX = re.compile(r"^([\w./-]+\.(?:rst|md|py|txt))(?::docstring of [\w.]+)?:(\d+): (?:WARNING|ERROR|CRITICAL): (.*)$")
GENERATED = re.compile(r"((?:generated|lock ?file|stubs?|docs?|schema|snapshots?|changes?)[^\n]{0,40}(?:out of date|out-of-date|not up[- ]to[- ]date|outdated)"
                       r"|(?:out of date|not up to date)[^\n]{0,60}(?:regenerate|re-run|run)\b)", re.I)
COVERAGE_FAIL = re.compile(r"(Required test coverage of [\d.]+% not reached|fail[_-]under|Coverage failure|"
                           r"coverage (?:is )?(?:below|less than)|Jest: \"global\" coverage threshold)", re.I)
COVERAGE_ROW = re.compile(r"^([\w./-]+\.(?:py|[jt]sx?))\s+\d+\s+(\d+)\s+(?:\d+\s+\d+\s+)?(\d+)%\s*(.*)$")
GENERIC_LOC = re.compile(r"^(?:-->\s*|error\[[\w-]+\]:?\s*)?([\w./-]+\.(?:py|pyi|rst|md|txt|toml|ya?ml|[jt]sx?|c|h|cpp|rs|go)):(\d+)(?::\d+)?(?::|\s|$)")
PRERELEASE_JOB = re.compile(r"(pre-?release|nightly|\bdev(?:el)? deps|bleeding|upstream|\bHEAD\b|-pre\b|\bpre\b|"
                            r"latest deps|main branch of)", re.I)
RUN_CMD = re.compile(r"""run [`"']([^`"']{3,80})[`"']""", re.I)
RUFF_FLAKE = re.compile(r"^([\w./-]+\.pyi?):(\d+):(\d+): ([A-Z]{1,4}\d{2,4})\b:? ?(.*)$")
RUFF_NEW = re.compile(r"^\s*-->\s*([\w./-]+\.pyi?):(\d+):(\d+)")
RUFF_NEW_CODE = re.compile(r"^([A-Z]{1,4}\d{2,4}) (.*)$")
MYPY = re.compile(r"^([\w./-]+\.pyi?):(\d+):(?:\d+:)? error: (.*?)(?:\s+\[([\w-]+)\])?$")
PYRIGHT = re.compile(r"^\s*(/[^\s:]+\.pyi?):(\d+):\d+ - error: (.*)$")
TSC = re.compile(r"^([\w./@-]+\.tsx?)\((\d+),\d+\): error (TS\d+): (.*)$")
TSC2 = re.compile(r"^([\w./@-]+\.tsx?):(\d+):\d+ - error (TS\d+): (.*)$")
ESLINT_FILE = re.compile(r"^(/[^\s]+\.(?:[jt]sx?|mjs|cjs|vue))$")
ESLINT_ROW = re.compile(r"^\s+(\d+):\d+\s+error\s+(.*?)\s{2,}([\w@/-]+)$")
CODESPELL = re.compile(r"^([\w./-]+\.\w+):(\d+): (\w+) ==> (.*)$")
BLACK = re.compile(r"^would reformat ([\w./-]+\.pyi?)")
PRETTIER = re.compile(r"^\[warn\] ([\w./@-]+\.\w+)$")
PRECOMMIT_HOOK = re.compile(r"^(.+?)\.{3,}(?:\([^)]*\))?Failed$")
PRECOMMIT_MOD = re.compile(r"^- files were modified by this hook")
DIFF_FILE = re.compile(r"^(?:\+\+\+|---) (?:a/|b/)?([\w./-]+\.\w+)")

# ---------- project rules ----------
RULES = [
    (re.compile(r"(news ?fragment|towncrier|newsfragments/|changelog entry|CHANGELOG|changes/\d+|release ?note)", re.I),
     "changelog", "Add the change-log / news entry this project asks for"),
    (re.compile(r"(CHANGES\.(?:md|rst)|skip news|change line to|news entry|add a news)", re.I),
     "changelog", "Add the change-log / news entry this project asks for"),
    (re.compile(r"(\.mailmap|AUTHORS(?:\.\w+)? file|mailmap_check|not (?:found|listed) in .*authors)", re.I),
     "authors", "Add your name and email to the project's authors / .mailmap file"),
    (re.compile(r"(\bDCO\b|Signed-off-by)", re.I), "dco", "Sign your commits: git commit --amend -s, then force-push"),
    (re.compile(r"(\bCLA\b|contributor license agreement)", re.I), "cla", "Sign the project's CLA (link is in the PR checks)"),
    (re.compile(r"(semantic(?:-| )pull(?:-| )request|PR title|conventional commit|title must|does not match the pattern)", re.I),
     "title", "Rename the PR title to the format the project wants"),
    (re.compile(r"(missing (?:required )?label|label(?:s)? (?:is|are) required|needs a label)", re.I),
     "label", "A maintainer label is missing; ask a maintainer or add it"),
    (re.compile(r"(commit messages? (?:must|should|is missing|are missing|format)|must end with a period|"
                r"commit subject|Signed-off-by trailer|banned trailer|Co-authored-by.*(?:not allowed|banned)|"
                r"Generated with \[?Claude|trailer)", re.I),
     "commit-message", "Reword your commit message(s) the way the project asks, then force-push"),
    (re.compile(r"(checklist|checkbox|PR template|pull request template|unchecked)", re.I),
     "template", "Fill in / tick the PR template checklist in the PR description"),
    (re.compile(r"(cannot be merged because it has .*label|DO NOT MERGE|do-not-merge|blocked by label)", re.I),
     "blocking-label", "A blocking label is on the PR (e.g. DO NOT MERGE); it clears when a maintainer removes it"),
    (re.compile(r"(milestone)", re.I), "milestone", "A maintainer has to set the milestone; nothing to change in your code"),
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
    (re.compile(r"(: command not found|Version [\d.]+ was not found in the local cache|is not installed on this runner|"
                r"requires Clang|compiler .*not supported|unsupported compiler|toolchain .*mismatch)", re.I),
     "runner-env", "The CI machine is missing a tool or has the wrong version (runner image changed)"),
    (re.compile(r"(couldn't find remote ref|fatal: reference is not a tree|refs/pull/\d+/merge.*not|"
                r"Failed to FinalizeArtifact|Failed to CreateArtifact|Unexpected token '<'|upload-artifact.*(?:fail|error)|"
                r"Artifact storage quota|(?:fetch|download)\w*[^\n]{0,80}(?:timed out|timeout))", re.I),
     "github", "GitHub itself failed (checkout of a closed/changed PR, artifact upload, or a download timed out)"),
    (re.compile(r"(Resource not accessible by integration|Bad credentials|must have admin rights|"
                r"secrets? (?:are|is) not available|Input required and not supplied: (?:token|github-token))", re.I),
     "permissions", "The workflow lacks a permission or secret (common on PRs from forks)"),
    (re.compile(r"(lost communication with the server|runner has received a shutdown signal|No space left on device|"
                r"exceeded the maximum execution time|The operation was canceled|Killed\s*$|out of memory|"
                r"MemoryError|exit code 137)", re.I),
     "runner", "The CI machine stopped, ran out of space or memory, or timed out"),
    (re.compile(r"(Codecov: Failed|codecov.*(?:error|failed)|Error uploading to codecov|Token required)", re.I),
     "coverage-upload", "The coverage upload service failed"),
]

DEPS = re.compile(r"(ResolutionImpossible|No matching distribution found|Could not find a version that satisfies|"
                  r"npm ERR! (?:code )?ERESOLVE|ERR_PNPM_|yarn.*(?:error|Couldn't find)|pip.*conflict|"
                  r"ModuleNotFoundError: No module named|No module named '|No solution found when resolving|"
                  r"requirements are unsatisfiable)", re.I)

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
    # the step that really failed ends with "Process completed with exit code"; other ##[error]s can be warnings
    for cmd, a, b in reversed(parts):
        if any(l.startswith("##[error]Process completed with exit code") for l in lines[a:b]):
            return cmd, a, b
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
    ends = [k for k, l in enumerate(region) if l.startswith("##[endgroup]")]
    # the step's real output: after the echoed script/env header, without skip/pass noise
    output = [l for l in region[(ends[0] + 1 if ends else 0):] if not NOISE.match(l.strip())]
    text = "\n".join(region)
    last = [l for l in region[-40:] if not l.startswith(("+", "-", " ", "\t")) or l.startswith(("- ", "-- "))]
    tail = "\n".join([job_name, cmd] + [l for l in region if l.startswith("##[error]")] + last)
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
        s = ANNOT.sub("", l.strip())
        l = ANNOT.sub("", l)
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
        elif m := SPHINX.match(s):
            add("docs", "sphinx", m.group(1), m.group(2), "", m.group(3))
        elif m := RICH_ROW.match(s):
            if m.group(1) != "File":
                add("test", "pytest", m.group(1), m.group(4) or m.group(3), m.group(2).strip(), m.group(5).strip())
        elif m := CODESPELL.match(s):
            add("lint", "codespell", m.group(1), m.group(2), "", f"'{m.group(3)}' looks misspelled (suggest {m.group(4)[:40]})")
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

    if COVERAGE_FAIL.search(tail):
        for l in region[-400:]:
            if (m := COVERAGE_ROW.match(l.strip())) and int(m.group(2)) > 0:
                add("coverage", "coverage", m.group(1), 0, "", f"{m.group(3)}% covered, missing: {m.group(4)[:80]}")
        add("coverage", "coverage", "", 0, "", _line_of(region[-40:], COVERAGE_FAIL))
    for l in region:
        if m := GENERATED.search(l):
            cmd_m = RUN_CMD.search(l)
            add("generated", "generated-files", "", 0, "", l.strip()[:200])
            if cmd_m:
                findings[-1]["run"] = cmd_m.group(1)
            break

    for l in output:
        st = ANNOT.sub("", l.strip())
        if (m := GENERIC_LOC.match(st)) and not any(x["file"] == _norm(m.group(1)) and x["line"] == int(m.group(2))
                                                    for x in findings):
            add("lint", "checker", m.group(1), m.group(2), "", st[:200])
        if len(findings) >= 40:
            break

    # Python tracebacks: last exception + frames inside the repo
    frames = [(_norm(m.group(1)), int(m.group(2))) for l in region for m in [PY_FRAME.search(l)] if m]
    frames = [f for f in frames if f[0]]
    exc = ""
    for l in region:
        if m := PY_EXC.match(l.strip()):
            if not m.group(1).endswith("Warning"):
                exc = f"{m.group(1)}: {m.group(2)}".strip(": ")
    node_frames = [(_norm(m.group(1)), int(m.group(2))) for l in region for m in [NODE_FRAME.search(l)] if m]
    node_frames += [(_norm(m.group(1)), int(m.group(2))) for l in region for m in [VITEST_FRAME.search(l)] if m]
    node_frames = [f for f in node_frames if f[0] and "node_modules" not in f[0] and not f[0].startswith("node:")]

    rules = []
    for rx, code, advice in RULES:
        if m := rx.search(tail):
            body_hit = _line_of([l for l in output if not l.startswith("##[")], rx)
            rules.append({"rule": code, "advice": advice, "evidence": body_hit or first_message(region)})
    infra = []
    for rx, code, what in INFRA:
        if rx.search(tail):
            infra.append({"infra": code, "what": what,
                          "evidence": _line_of(output[-40:], rx) or _line_of([l for l in region if l.startswith("##[error]")], rx)})
    deps = _line_of(output, DEPS)
    body = [l for l in output if "--timeout" not in l and "GITHUB_" not in l and not l.startswith("+ ")]
    flaky = _line_of(body, FLAKY_HINT)

    step_kind = ("lint" if LINT_STEP.search(cmd + " " + job_name) else
                 "type" if TYPE_STEP.search(cmd + " " + job_name) else
                 "docs" if DOCS_STEP.search(cmd + " " + job_name) else "")

    return {
        "step": cmd[:200],
        "step_kind": step_kind,
        "prerelease_job": bool(PRERELEASE_JOB.search(job_name)),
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
