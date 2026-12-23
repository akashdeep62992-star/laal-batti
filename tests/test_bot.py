import json

import app as webapp
from laal_batti import cli, report


def sample_result():
    case = json.loads((webapp.SAMPLES / "sympy-31937.json").read_text(encoding="utf-8"))
    return webapp.replay(case)


def test_markdown_has_marker_light_and_command():
    text = report.markdown(sample_result(), "https://example.org")
    assert text.startswith(report.MARKER)
    assert "🔴" in text and "ruff check" in text
    assert "https://example.org/?pr=https://github.com/sympy/sympy/pull/31937" in text


def test_pr_from_workflow_run_event(tmp_path, monkeypatch):
    ev = tmp_path / "event.json"
    ev.write_text(json.dumps({"workflow_run": {"pull_requests": [{"number": 42}], "head_sha": "abc"}}))
    monkeypatch.setenv("GITHUB_EVENT_PATH", str(ev))
    monkeypatch.setenv("GITHUB_REPOSITORY", "o/r")
    assert cli.pr_from_event() == "https://github.com/o/r/pull/42"


def test_fork_pr_found_by_commit_search(tmp_path, monkeypatch):
    ev = tmp_path / "event.json"
    ev.write_text(json.dumps({"workflow_run": {"pull_requests": [], "head_sha": "abc123"}}))
    monkeypatch.setenv("GITHUB_EVENT_PATH", str(ev))
    monkeypatch.setenv("GITHUB_REPOSITORY", "o/r")
    monkeypatch.setattr(cli.github, "get", lambda path: {"items": [{"number": 7}]} if "sha:abc123" in path else {})
    assert cli.pr_from_event() == "https://github.com/o/r/pull/7"


def test_comment_is_updated_not_duplicated(monkeypatch):
    calls = []

    def fake(method, path, body=None):
        calls.append((method, path))
        return [{"id": 5, "body": report.MARKER + " old"}] if method == "GET" else {}

    monkeypatch.setattr(cli, "_api", fake)
    assert cli.upsert_comment("https://github.com/o/r/pull/3", "new") == "updated"
    assert ("PATCH", "/repos/o/r/issues/comments/5") in calls
    assert not any(m == "POST" for m, _ in calls)


def test_first_comment_is_created(monkeypatch):
    calls = []
    monkeypatch.setattr(cli, "_api", lambda m, p, b=None: calls.append((m, p)) or ([] if m == "GET" else {}))
    assert cli.upsert_comment("https://github.com/o/r/pull/3", "new") == "created"
    assert ("POST", "/repos/o/r/issues/3/comments") in calls
