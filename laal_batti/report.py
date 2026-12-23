"""Markdown report of an analysis, for PR comments and the command line."""
from __future__ import annotations

from . import steps

EMOJI = {"red": "🔴", "amber": "🟠", "green": "🟢", "grey": "⚪"}
MARKER = "<!-- laal-batti -->"
HEAD = {
    "yours": "Fix needed in your change", "rule": "A project rule needs you", "elsewhere": "Unclear, see below",
    "unknown": "Could not tell for sure", "flaky": "Probably not your fault: re-run first",
    "main": "Not your fault: already broken for everyone", "infra": "Not your fault: CI hiccup",
    "green": "No failing GitHub Actions jobs right now", "running": "CI is still running",
}


def markdown(result: dict, app_url: str = "") -> str:
    lines = [MARKER, f"### 🚦 Laal Batti: {HEAD.get(result['overall'], result['overall'])}", ""]
    for j in result["jobs"]:
        j.setdefault("advice", steps.advice(j))
        j.setdefault("commands", steps.commands(j))
        lines.append(f"**{EMOJI.get(j['light'], '')} {j['title']}** ({j['confidence']} confidence) · "
                     f"[{j['job']}]({j['job_url']})")
        for r in j["reasons"][:2]:
            lines.append(f"- {r}")
        for a in j["advice"][:2]:
            lines.append(f"- ➜ {a}")
        if j["commands"]:
            lines.append("```bash\n" + "\n".join(j["commands"][:3]) + "\n```")
        lines.append("")
    if result.get("more_jobs"):
        lines.append(f"_{result['more_jobs']} more failing job(s) not shown._")
    link = f"[Open the full report]({app_url}/?pr={result['url']})" if app_url else ""
    lines.append(f"<sub>Laal Batti: rules decide the light, AI never does. {link}</sub>")
    return "\n".join(lines)
