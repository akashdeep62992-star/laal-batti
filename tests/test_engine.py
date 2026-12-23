from laal_batti.logs import clean_line
from laal_batti.parse import find
from laal_batti.verdict import decide, mentions, touches


def log(*step_lines, cmd="pytest"):
    return "\n".join([f"##[group]Run {cmd}", *step_lines, "##[error]Process completed with exit code 1."])


def test_clean_line_strips_timestamp_colour_email_token():
    raw = "2026-12-23T07:21:43.1098271Z \x1b[31mFAILED\x1b[0m by a@b.com ghp_" + "a" * 30
    out = clean_line(raw)
    assert out.startswith("FAILED")
    assert "a@b.com" not in out and "<email hidden>" in out
    assert "ghp_" not in out


def test_pytest_failure_in_changed_file_is_yours():
    f = find(log("FAILED pkg/tests/test_core.py::test_add - AssertionError: 3 != 4"))
    assert f["findings"][0]["file"] == "pkg/tests/test_core.py"
    d = decide(f, ["pkg/core.py", "pkg/tests/test_core.py"], "success")
    assert d["verdict"] == "yours" and d["confidence"] == "high"


def test_test_file_maps_to_changed_module():
    assert touches("pkg/tests/test_core.py", ["pkg/core.py"]) == "pkg/core.py"
    assert touches("pkg/tests/test_utils.py", ["other/utils.py"]) == ""  # too generic a name


def test_failure_elsewhere_with_green_base_is_unclear_not_a_guess():
    f = find(log("FAILED pkg/tests/test_other.py::test_x - KeyError: 'a'"))
    d = decide(f, ["pkg/core.py"], "success")
    assert d["verdict"] == "elsewhere" and d["light"] == "grey"


def test_failure_elsewhere_with_red_base_is_main():
    f = find(log("FAILED pkg/tests/test_other.py::test_x - KeyError: 'a'"))
    d = decide(f, ["pkg/core.py"], "failure")
    assert d["verdict"] == "main" and d["light"] == "green"


def test_red_on_other_prs_when_base_unknown_is_main():
    f = find(log("FAILED pkg/tests/test_other.py::test_x - KeyError: 'a'"))
    d = decide(f, ["pkg/core.py"], None, {"checked": 5, "failing": 4})
    assert d["verdict"] == "main"


def test_ruff_lines_parse_with_file_and_line():
    f = find(log("pkg/core.py:12:5: F401 `os` imported but unused", cmd="ruff check ."))
    x = f["findings"][0]
    assert (x["tool"], x["file"], x["line"]) == ("ruff/flake8", "pkg/core.py", 12)


def test_new_ruff_format():
    f = find(log("W291 [*] Trailing whitespace", "  --> sympy/a/b.py:78:5", cmd="ruff check sympy"))
    assert f["findings"][0]["file"] == "sympy/a/b.py" and f["findings"][0]["line"] == 78


def test_mypy_and_tsc():
    f = find(log("pkg/core.py:7: error: Incompatible return value type  [return-value]",
                 "src/app.ts(3,5): error TS2322: Type 'string' is not assignable", cmd="check"))
    tools = {x["tool"] for x in f["findings"]}
    assert tools == {"mypy", "tsc"}


def test_network_error_is_infra_even_on_your_pr():
    f = find(log("pip._vendor.urllib3.exceptions.ReadTimeoutError: HTTPSConnectionPool read timed out",
                 cmd="pip install -e ."))
    d = decide(f, ["pkg/core.py"], "success")
    assert d["verdict"] == "infra"


def test_authors_check_is_rule():
    f = find(log("The following authors are not in .mailmap:", "  Someone", cmd="bin/mailmap_check.py"))
    d = decide(f, ["pkg/core.py"], "success")
    assert d["verdict"] == "rule" and d["light"] == "amber"


def test_changelog_word_deep_in_log_does_not_trigger_rule():
    lines = ["see CHANGELOG for details"] + ["ok"] * 60 + ["FAILED pkg/tests/test_core.py::test_a - assert 1"]
    f = find(log(*lines))
    assert f["rules"] == []


def test_timeout_flag_in_command_is_not_flaky():
    f = find(log("FAILED pkg/tests/test_b.py::test_b - AssertionError", cmd="pytest --timeout 10"))
    assert f["flaky_hint"] == ""


def test_pytest_timeout_failure_is_flaky_when_not_your_file():
    f = find(log("FAILED pkg/tests/test_b.py::test_b - Failed: Timeout (>10.0s) from pytest-timeout."))
    d = decide(f, ["pkg/core.py"], None)
    assert d["verdict"] == "flaky"


def test_error_text_naming_your_file_is_yours():
    f = find(log("Only in /tmp/x/tagco/java-sdk: AGENTS.md", cmd="diff -r a b"))
    d = decide(f, ["java-sdk/AGENTS.md", "go-sdk/AGENTS.md"], None)
    assert d["verdict"] == "yours"


def test_dotted_module_in_error_maps_to_changed_file():
    m = mentions(["AttributeError: module 'airflow.providers.segment.get_provider_info' has no attribute 'x'"],
                 ["providers/segment/src/airflow/providers/segment/get_provider_info.py"])
    assert m and m[0]["file"].endswith("get_provider_info.py")


def test_site_packages_frames_are_ignored():
    f = find(log("Traceback (most recent call last):",
                 '  File "/usr/lib/python3.12/site-packages/x/y.py", line 3, in f',
                 '  File "/home/runner/work/proj/proj/pkg/core.py", line 9, in g',
                 "ValueError: bad"))
    assert f["frames"] == [("pkg/core.py", 9)]
    assert decide(f, ["pkg/core.py"], "success")["verdict"] == "yours"


def test_post_job_cleanup_is_not_part_of_the_failure():
    text = log("FAILED pkg/tests/test_core.py::test_a - assert 1") + "\nPost job cleanup.\nfatal: unable to access x"
    f = find(text)
    assert f["infra"] == []


def test_annotation_prefixed_tsc_error():
    f = find(log("##[error]test/types/schema.test.ts(2467,24): error TS2345: Argument of type 'X'", cmd="npm run tsc"))
    x = f["findings"][0]
    assert (x["tool"], x["file"], x["line"]) == ("tsc", "test/types/schema.test.ts", 2467)


def test_name_and_email_lines_hide_the_person():
    assert clean_line("\tAnjali Mishra <anjali@example.org>").strip() == "<person hidden>"
    assert "Rajhans" not in clean_line("Person: Akshay Rajhans <a@b.in>")


def test_rich_failure_summary_table():
    f = find(log("│  tests/test_json.py  │  test_indent  │  280            │  283         │  PanicException  │"))
    x = f["findings"][0]
    assert (x["file"], x["test"], x["line"]) == ("tests/test_json.py", "test_indent", 283)


def test_codespell_line():
    f = find(log("pkg/schema.py:12: Nd ==> And", cmd="pre-commit run"))
    assert f["findings"][0]["tool"] == "codespell"


def test_changes_md_rule():
    f = find(log("Please add '(#5937)' change line to CHANGES.md", cmd="grep CHANGES.md"))
    assert decide(f, ["src/x.py"], "success")["verdict"] == "rule"


def test_closed_pr_checkout_is_infra():
    f = find(log("fatal: couldn't find remote ref refs/pull/71151/merge", cmd="git fetch"))
    assert decide(f, ["src/x.py"], None)["verdict"] == "infra"


def test_real_failing_step_wins_over_warning_errors():
    text = "\n".join(["##[group]Run actions/checkout@v6", "##[error]error: failed to encode 'x.inc'",
                      "##[group]Run make lint", "doc/a.rst:12: line too long",
                      "##[error]Process completed with exit code 2."])
    f = find(text)
    assert f["step"] == "make lint"
    assert decide(f, ["doc/a.rst"], "success")["verdict"] == "yours"


def test_commit_message_rule():
    f = find(log("Commit abc must end with a period.", cmd="check commits"))
    assert decide(f, ["x.py"], "success")["verdict"] == "rule"


def test_runner_missing_tool_is_infra():
    f = find(log("line 6: unzip: command not found", cmd="install ccache"))
    assert decide(f, ["x.py"], "failure")["verdict"] == "infra"


def test_prerelease_job_failure_elsewhere_is_not_yours():
    f = find(log("FAILED pkg/tests/test_hits.py::test_hits - FutureWarning: seed"), "prerelease (ubuntu, py315)")
    d = decide(f, ["pkg/other.py"], "success")
    assert d["verdict"] == "main"


def test_durations_line_is_not_evidence():
    f = find(log("0.64s call     pkg/tests/test_core.py::test_a", "FAILED pkg/tests/test_b.py::test_b - x"))
    assert decide(f, ["pkg/tests/test_core.py"], "success")["verdict"] != "yours"


def test_one_of_many_matrix_jobs_failing_elsewhere_is_flaky():
    f = find(log("FAILED pkg/tests/test_b.py::test_b - AssertionError"))
    d = decide(f, ["pkg/core.py"], "success", None, {"total": 6, "failed": 1, "earlier_attempt_passed": False})
    assert d["verdict"] == "flaky"
