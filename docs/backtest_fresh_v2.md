# Fresh projects, engine v2 frozen (tag engine-freeze-2), 39 cases from 10 new repos

Real failed CI jobs scored: 39 (from 9 public repos)
Labels: {'NOT': 20, 'PR': 13, 'RULE': 6}

| | Correct | Accuracy |
|---|---|---|
| Baseline: "red CI = my fault" | 13/39 | 33% |
| Laal Batti | 15/39 | 38% |

- Not-your-fault and project-rule cases recognised: 6/26 (the baseline gets 0).
- Told "not your fault" when it really was the PR: 1.
- Said "unclear" instead of guessing: 20/39.
- **When it gives a verdict, it is right 15/19 = 79%.** (Baseline when it gives a verdict: always, 33%.)

| Repo | PR | Job | Label | Laal Batti | Note |
|---|---|---|---|---|---|
| Textualize/textual | #6743 | build (windows-latest, 3.11) | NOT | yours (**miss**) | Pre-existing tab-underline animation timing test failed on one Windows job only; unrelated |
| Textualize/textual | #6756 | build (ubuntu-latest, 3.9) | NOT | unknown (**miss**) | Python 3.9 not available on the Ubuntu 26.04 runner image; the PR's first commit (markdown |
| django/django | #22480 | black | PR | yours (ok) | black would reformat tests/expressions/tests.py, a file the PR modified. |
| django/django | #22481 | Windows, SQLite, Python 3.15 | PR | yours (ok) | The PR's own new test file_storage.test_prp_hardening fails on Windows (file mode 438 != 3 |
| django/django | #21405 | Windows, SQLite, Python 3.15 | PR | yours (ok) | Assertion on catalog count (7 != 5) that the PR added to i18n tests fails on Windows. |
| django/django | #22497 | check-commit-suffix | NOT | infra (ok) | actions/checkout could not connect to github.com (network failure). |
| django/django | #22520 | check-commit-suffix | RULE | unknown (**miss**) | Commit message check: commit subject does not end with a period. |
| eslint/eslint | #21714 | Verify Files | NOT | main (ok) | Lint error in source-code.js untouched by this codeql-action bump; same job failing on bas |
| eslint/eslint | #21709 | Test Ecosystem Plugin (eslint-plugin-uni | PR | main (**miss**) | PR bumped the pinned eslint-plugin-unicorn commit and that plugin's tests failed; main wit |
| eslint/eslint | #21718 | Verify Files | PR | yours (ok) | JSDoc lint errors in lib/eslint/eslint-helpers.js which the PR changed. |
| eslint/eslint | #21725 | Test (ubuntu-latest, 24.x, --experimenta | NOT | unknown (**miss**) | Docs-only PR; no-invalid-this tests fail with a TS parsing error under --experimental-tran |
| eslint/eslint | #21727 | Test (ubuntu-latest, 24.x, --experimenta | NOT | unknown (**miss**) | Same no-invalid-this parsing failure under Node --experimental-transform-types as other PR |
| fastapi/fastapi | #16977 | coverage-combine | PR | yours (ok) | Coverage fell below 100% because of uncovered lines 160-161 in fastapi/dependencies/utils. |
| fastapi/fastapi | #16985 | test-redistribute | NOT | unknown (**miss**) | Telemetry conftest import fails on an opentelemetry 1.46 DeprecationWarning (new upstream  |
| fastapi/fastapi | #16990 | test-redistribute | NOT | unknown (**miss**) | Same opentelemetry sdk._logs DeprecationWarning breaking conftest import in the sdist test |
| fastapi/fastapi | #16998 | coverage-combine | PR | yours (ok) | Coverage under 100% due to an uncovered line in fastapi/routing.py, which the PR modified  |
| fastapi/fastapi | #17001 | benchmark | PR | yours (ok) | The new dynamic-prefix benchmarks added by the PR timed out; the next commit gave them mor |
| langchain-ai/langchain | #42532 | lint (libs/text-splitters, 3.11) / Pytho | PR | yours (ok) | ruff FBT001 in the test function the PR added to test_text_splitters.py. |
| langchain-ai/langchain | #42542 | validate format | RULE | rule (ok) | PR title lint: no conventional-commit release type in the title. |
| langchain-ai/langchain | #42558 | validate format | RULE | rule (ok) | PR title lint: unknown release type 'core' in the title. |
| langchain-ai/langchain | #42597 | validate squash-merge has no banned trai | RULE | unknown (**miss**) | PR trailer lint: PR title/body contains a banned AI co-author/generated-with trailer. |
| langchain-ai/langchain | #42601 | lint (libs/core, 3.15) / Python 3.15 | PR | yours (ok) | mypy 'Statement is unreachable' in test_runnable.py, the test file the PR changed. |
| networkx/networkx | #9092 | prerelease (ubuntu, prerelease-py315) | NOT | elsewhere (**miss**) | SciPy/NumPy prerelease FutureWarning about np.random.seed fails test_hits; unrelated to th |
| networkx/networkx | #9154 | prerelease (ubuntu, prerelease-py314) | NOT | elsewhere (**miss**) | SciPy/NumPy prerelease FutureWarning about np.random.seed fails test_hits; unrelated to th |
| networkx/networkx | #9145 | prerelease (ubuntu, prerelease-py314) | NOT | elsewhere (**miss**) | SciPy/NumPy prerelease FutureWarning about np.random.seed fails test_hits; unrelated to th |
| networkx/networkx | #9158 | prerelease (ubuntu, prerelease-py313) | NOT | elsewhere (**miss**) | SciPy/NumPy prerelease FutureWarning about np.random.seed fails test_hits; unrelated to th |
| networkx/networkx | #9159 | prerelease (ubuntu, prerelease-py313) | NOT | elsewhere (**miss**) | SciPy/NumPy prerelease FutureWarning about np.random.seed fails test_hits; unrelated to th |
| pypa/pip | #14540 | Check PR template | RULE | rule (ok) | PR checklist check: required pip PR checklist missing from the PR body. |
| pypa/pip | #14541 | Check PR template | RULE | main (**miss**) | PR checklist check: CONTRIBUTING.md checkbox not ticked. |
| scikit-image/scikit-image | #8463 | build-windows-cp3.12 | NOT | unknown (**miss**) | 'unzip: command not found' on the Windows runner while installing ccache; same on base and |
| scikit-image/scikit-image | #8467 | macos-latest-cp3.12 | NOT | unknown (**miss**) | pip could not resolve files.pythonhosted.org on the macOS runner (network). |
| scikit-image/scikit-image | #8466 | build-windows-cp3.12 | NOT | main (ok) | 'unzip: command not found' on the Windows runner installing ccache; base branch failing to |
| scikit-image/scikit-image | #8285 | test-linux-cp3.12-pre / linux-cp3.12-pre | NOT | yours (**miss**) | Prerelease job: NumPy RNG FutureWarning and SciPy SparseEfficiencyWarning across unrelated |
| scikit-image/scikit-image | #7977 | windows-cp3.14-default | NOT | unknown (**miss**) | Windows runner toolchain mismatch: MSVC STL requires Clang 22 but clang 20 is installed; C |
| sphinx-doc/sphinx | #14967 | docs-lint | PR | unknown (**miss**) | sphinx-lint line-too-long in doc/usage/advanced/intl.rst, the file the PR edited. |
| sphinx-doc/sphinx | #14896 | Docutils HEAD | NOT | unknown (**miss**) | Only the Docutils HEAD job fails, in test_html5_rubric which the toctree PR did not touch  |
| sphinx-doc/sphinx | #14974 | pyrefly | PR | unknown (**miss**) | pyrefly bad-argument-type in the test the PR added to test_ext_autosummary.py. |
| sphinx-doc/sphinx | #14981 | Python 3.16 (free-threaded) | NOT | unknown (**miss**) | Linkcheck test got 'timeout' instead of 'redirected' on one job; flaky network-timing test |
| sphinx-doc/sphinx | #14980 | ty | PR | unknown (**miss**) | ty no-matching-overload error in tests/test_extensions/test_ext_graphviz.py, which the PR  |
