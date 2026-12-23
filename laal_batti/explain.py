"""AI explains the error in plain words. It never chooses the verdict.

Checks before we show it:
- every file name it mentions must appear in the log excerpt, the findings or the PR's files;
- it must be short and have the expected fields.
Otherwise (or with no key, or on error) we fall back to a plain template.
"""
from __future__ import annotations

import json
import os
import re
import time
import urllib.request
from collections import defaultdict, deque
from pathlib import Path

API_URL = "https://api.prod.adaptionlabs.ai/api/v1/chat/completions"
DEFAULT_MODEL = "gemma-4-26b-a4b-it"
TIMEOUT = 25
PER_HOUR = 30

PROMPT = """You help an open-source contributor understand why one CI job failed.
You get: the job name, the verdict our rules already decided (do NOT change or argue with it),
the files the pull request changed, and an excerpt of the failing log.
Return ONLY JSON: {"what": "...", "why": "...", "fix": "..."}
- what: one sentence, what failed (name the test, check or tool).
- why: one or two sentences, the most likely cause, quoting the key error text.
- fix: one or two sentences, what to change or do. If the verdict says it is not the contributor's
  fault, say what to do instead of changing code.
Plain English, no markdown. Only mention file names that appear in the input. Never invent."""

FILEISH = re.compile(r"\b[\w./-]+\.(?:py|pyi|js|jsx|ts|tsx|mjs|cjs|toml|cfg|yml|yaml|json|rst|md|txt|lock)\b")
_calls: dict[str, deque] = defaultdict(deque)


def _load_dotenv() -> None:
    env = Path(__file__).resolve().parent.parent / ".env"
    if env.exists():
        for line in env.read_text(encoding="utf-8-sig").splitlines():
            if "=" in line and not line.lstrip().startswith("#"):
                k, v = line.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


def api_key() -> str | None:
    _load_dotenv()
    # keys pasted into a hosting dashboard often carry a trailing newline or quotes
    return (os.environ.get("ADAPTION_API_KEY") or "").strip().strip('"').strip("'").strip() or None


def allow(client: str) -> bool:
    now = time.time()
    q = _calls[client]
    while q and now - q[0] > 3600:
        q.popleft()
    if len(q) >= PER_HOUR:
        return False
    q.append(now)
    return True


def call_model(user: str, key: str) -> dict:
    body = {
        "model": os.environ.get("ADAPTION_MODEL", DEFAULT_MODEL),
        "messages": [{"role": "system", "content": PROMPT}, {"role": "user", "content": user}],
        "response_format": {"type": "json_object"},
        "temperature": 0,
        "max_tokens": 400,
    }
    req = urllib.request.Request(API_URL, data=json.dumps(body).encode(), method="POST",
                                 headers={"Content-Type": "application/json", "Authorization": f"Bearer {key}"})
    with urllib.request.urlopen(req, timeout=TIMEOUT) as r:
        data = json.loads(r.read())
    content = data["choices"][0]["message"]["content"].strip()
    content = content.removeprefix("```json").removeprefix("```").removesuffix("```")
    return json.loads(content)


def build_input(job: dict, changed: list[str]) -> str:
    found = job.get("found") or {}
    return (f"Job: {job['job']} (workflow {job['workflow']})\n"
            f"Failing step: {found.get('step', '')}\n"
            f"Verdict (fixed): {job['title']}. Reasons: {' '.join(job['reasons'])}\n"
            f"Files changed in the PR: {', '.join(changed[:40])}\n"
            f"Log excerpt:\n{found.get('excerpt', '')[:6000]}")


def check(ai: dict, evidence: str) -> str | None:
    """Return a reason to reject, or None if the answer passes."""
    if not isinstance(ai, dict):
        return "not an object"
    for k in ("what", "why", "fix"):
        v = ai.get(k)
        if not isinstance(v, str) or not v.strip():
            return f"missing {k}"
        if len(v) > 600:
            return f"{k} too long"
    for name in FILEISH.findall(" ".join(ai[k] for k in ("what", "why", "fix"))):
        base = name.rsplit("/", 1)[-1]
        if base not in evidence:
            return f"mentions {name}, which is not in the log or the PR"
    return None


def template(job: dict) -> dict:
    found = job.get("found") or {}
    f = (found.get("findings") or [None])[0]
    if f:
        where = f["file"] + (f":{f['line']}" if f["line"] else "") if f["file"] else ""
        what = f"{f['tool']} reported a {f['kind']} failure" + (f" in {where}" if where else "") + \
               (f" ({f['test']})" if f["test"] else "") + "."
        why = f["message"] or found.get("exception") or "See the error lines below."
    else:
        what = f"The step \"{found.get('step', '?')[:80]}\" failed."
        why = found.get("exception") or (found.get("error_lines") or ["See the log excerpt below."])[0]
    return {"what": what, "why": why, "fix": " ".join(job.get("advice", [])[:1]), "by": "rules"}


def explain(job: dict, changed: list[str], client: str = "local", caller=call_model) -> dict:
    key = api_key()
    if not key or job.get("found") is None:
        return template(job)
    if not allow(client):
        out = template(job)
        out["note"] = "AI limit reached for this hour; showing the plain version."
        return out
    found = job["found"]
    evidence = " ".join([found.get("excerpt", ""), found.get("step", ""), job.get("job", ""), " ".join(changed),
                         " ".join(found.get("tail", [])), json.dumps(found.get("findings", []))])
    try:
        ai = caller(build_input(job, changed), key)
    except Exception as e:  # network, timeout, bad JSON
        out = template(job)
        out["note"] = f"AI unavailable ({type(e).__name__}); showing the plain version."
        return out
    bad = check(ai, evidence)
    if bad:
        out = template(job)
        out["note"] = f"AI answer rejected ({bad}); showing the plain version."
        return out
    return {"what": ai["what"].strip(), "why": ai["why"].strip(), "fix": ai["fix"].strip(), "by": "ai"}
