"""Clean raw GitHub Actions logs: drop timestamps and colour codes, hide emails, keep the useful part."""
from __future__ import annotations

import re

TS = re.compile(r"^\ufeff?\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d\.\d+Z ?")
ANSI = re.compile(r"\x1b\[[0-9;?]*[A-Za-z]|\x1b\]8;;[^\x07\x1b]*(?:\x07|\x1b\\)")
EMAIL = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
TOKENISH = re.compile(r"\b(gh[pousr]_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,})\b")
KEEP_TAIL = 900
MAX_LINES = 2500


PERSON = re.compile(r"[^\t<>]{1,80}<<email hidden>>.*$")


def clean_line(line: str) -> str:
    line = TS.sub("", line)
    line = ANSI.sub("", line)
    line = EMAIL.sub("<email hidden>", line)
    if "<<email hidden>>" in line:  # "Name <email>" lines: hide the person too
        line = PERSON.sub("<person hidden>", line)
    line = TOKENISH.sub("<secret hidden>", line)
    return line.rstrip()


def clean_log(raw: str) -> str:
    """Keep step markers, error lines with context, and the tail. Cap the size."""
    lines = [clean_line(l) for l in raw.splitlines()]
    n = len(lines)
    if n <= MAX_LINES:
        return "\n".join(lines)
    keep = set(range(max(0, n - KEEP_TAIL), n))
    for i, l in enumerate(lines):
        if l.startswith("##[group]Run ") or l.startswith("##[error]"):
            keep.update(range(i, min(n, i + 3)))
        elif ERRORISH.search(l):
            keep.update(range(max(0, i - 3), min(n, i + 6)))
        if len(keep) > MAX_LINES:
            break
    out, last = [], -2
    for i in sorted(keep)[:MAX_LINES]:
        if i != last + 1:
            out.append("... (lines skipped) ...")
        out.append(lines[i])
        last = i
    return "\n".join(out)


ERRORISH = re.compile(
    r"(Traceback \(most recent call last\)|^FAILED |^ERROR |^E   |error:|Error:|"
    r"AssertionError|FAIL\b|✕|×|● |Failed$|- hook id:|^Only in |^diff )"
)


def steps(log: str) -> list[tuple[str, int, int]]:
    """Split a cleaned log into steps: (step command line, start index, end index)."""
    lines = log.splitlines()
    marks = [i for i, l in enumerate(lines) if l.startswith("##[group]Run ")]
    out = []
    for k, i in enumerate(marks):
        end = marks[k + 1] if k + 1 < len(marks) else len(lines)
        out.append((lines[i][len("##[group]Run "):], i, end))
    return out
