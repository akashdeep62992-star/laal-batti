import pytest

from laal_batti import explain

JOB = {
    "job": "tests (3.12)", "workflow": "CI", "title": "Your change broke this", "reasons": ["x"],
    "advice": ["Run the commands below."],
    "found": {"step": "pytest", "excerpt": "FAILED pkg/tests/test_core.py::test_add - AssertionError: 3 != 4",
              "findings": [{"kind": "test", "tool": "pytest", "file": "pkg/tests/test_core.py", "line": 0,
                            "test": "test_add", "message": "AssertionError: 3 != 4"}],
              "exception": "AssertionError: 3 != 4", "error_lines": []},
}


@pytest.fixture(autouse=True)
def key(monkeypatch):
    monkeypatch.setenv("ADAPTION_API_KEY", "test")
    explain._calls.clear()


def test_good_answer_is_used():
    ai = {"what": "test_add failed.", "why": "It expected 4 but got 3 (AssertionError: 3 != 4).",
          "fix": "Check the add logic in pkg/core.py."}
    out = explain.explain(JOB, ["pkg/core.py"], caller=lambda u, k: ai)
    assert out["by"] == "ai" and out["what"] == "test_add failed."


def test_invented_file_is_rejected():
    ai = {"what": "x failed.", "why": "Bug in pkg/math_utils.py.", "fix": "Edit pkg/math_utils.py."}
    out = explain.explain(JOB, ["pkg/core.py"], caller=lambda u, k: ai)
    assert out["by"] == "rules" and "math_utils.py" in out["note"]


def test_missing_field_is_rejected():
    out = explain.explain(JOB, ["pkg/core.py"], caller=lambda u, k: {"what": "x"})
    assert out["by"] == "rules"


def test_model_error_falls_back():
    def boom(u, k):
        raise TimeoutError
    out = explain.explain(JOB, ["pkg/core.py"], caller=boom)
    assert out["by"] == "rules" and "TimeoutError" in out["note"]


def test_no_key_uses_template(monkeypatch):
    monkeypatch.setenv("ADAPTION_API_KEY", "")
    out = explain.explain(JOB, ["pkg/core.py"], caller=lambda u, k: 1 / 0)
    assert out["by"] == "rules" and "test_core.py" in out["what"]


def test_rate_limit_per_visitor():
    ai = {"what": "a.", "why": "b.", "fix": "c."}
    for _ in range(explain.PER_HOUR):
        explain.explain(JOB, [], client="v1", caller=lambda u, k: ai)
    assert explain.explain(JOB, [], client="v1", caller=lambda u, k: ai)["by"] == "rules"
    assert explain.explain(JOB, [], client="v2", caller=lambda u, k: ai)["by"] == "ai"


def test_key_with_trailing_newline_is_trimmed(monkeypatch):
    monkeypatch.setenv("ADAPTION_API_KEY", ' "abc123"\n')
    assert explain.api_key() == "abc123"
