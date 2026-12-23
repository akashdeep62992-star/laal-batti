# Backtest on real failed CI jobs (labels_b.json)

Real failed CI jobs scored: 43 (from 9 public repos)
Labels: {'PR': 31, 'NOT': 9, 'RULE': 3}

| | Correct | Accuracy |
|---|---|---|
| Baseline: "red CI = my fault" | 31/43 | 72% |
| Laal Batti | 26/43 | 60% |

- Not-your-fault and project-rule cases recognised: 2/12 (the baseline gets 0).
- Told "not your fault" when it really was the PR: 1.
- Said "unclear" instead of guessing: 13/43.
- **When it gives a verdict, it is right 26/30 = 87%.** (Baseline when it gives a verdict: always, 72%.)

| Repo | PR | Job | Label | Laal Batti | Note |
|---|---|---|---|---|---|
| apache/iceberg-python | #4777 | lint-and-unit-test (3.13) | PR | yours (ok) | PR's new test leaked an unclosed sqlite catalog (ResourceWarning); next PR commit closes t |
| apache/iceberg-python | #4911 | lint-and-unit-test (3.13) | PR | yours (ok) | Failing test hits ValueError in partition inference the PR rewrote; follow-up commit fixes |
| apache/iceberg-python | #4901 | docs | PR | unknown (**miss**) | mkdocs could not import upsert_util after the PR's merge left a duplicate function signatu |
| apache/iceberg-python | #4969 | lint-and-unit-test (3.11) | PR | yours (ok) | mypy 'unreachable' errors in tests/catalog/test_rest_auth.py, a file the PR edits. |
| apache/iceberg-python | #4989 | lint-and-unit-test (3.11) | PR | yours (ok) | mypy call-arg errors in tests/expressions/test_literals.py lines the PR added. |
| huggingface/transformers | #51279 | pr-ci / Check code quality | PR | yours (ok) | ty type check: too many positional args at cache.py:577, code in the PR's changed file. |
| huggingface/transformers | #51043 | pr-ci / tests_non_model / tests_non_mode | PR | yours (ok) | CB tests fail loading kernels-community/sampling (401/not found), a hub kernel the PR's hu |
| huggingface/transformers | #50115 | pr-ci / Check repository consistency | PR | yours (ok) | check_auto: auto_mappings.py not regenerated for the PR's new yue2_head config. |
| huggingface/transformers | #49882 | pr-ci / Check code quality | PR | yours (ok) | ruff format would reformat tests/quantization/finegrained_fp8/test_fp8.py, which the PR ed |
| huggingface/transformers | #52321 | pr-ci / tests_generate / tests_generate  | NOT | elsewhere (**miss**) | Only failure is zonos3_small generate-from-cache shape off by one; PR only touches DeepSee |
| open-telemetry/opentelemetry-python-contrib | #4178 | misc / precommit | PR | yours (ok) | pre-commit ruff fixed unsorted/deprecated imports and reformatted package.py, a file the P |
| pandas-dev/pandas | #71106 | Pyodide build | PR | yours (ok) | PR's new test_numeric_only_includes_bool raises NameError (pa_version_under20p0 not import |
| pandas-dev/pandas | #72023 | Pyodide build | PR | yours (ok) | PR's new test_deferred_take concurrency tests start threads, which fail on Pyodide (can't  |
| pandas-dev/pandas | #72893 | Linux-32-bit | PR | yours (ok) | PR's new test_add_datetimeindex_near_bounds raises OutOfBoundsDatetime on the 32-bit build |
| pandas-dev/pandas | #73183 | cleanup | NOT | infra (ok) | Post-close cache cleanup job got HTTP 403 from the GitHub cache API (token permission); un |
| pandas-dev/pandas | #71151 | Linux-Musl | NOT | unknown (**miss**) | Checkout failed: refs/pull/71151/merge gone because the PR was closed seconds before the j |
| psf/black | #5926 | lint | PR | yours (ok) | pre-commit reflowed the PR's own new CHANGES.md entry (line wrap formatting). |
| psf/black | #5938 | check | RULE | main (**miss**) | Changelog check: no '(#5938)' line in CHANGES.md and no 'ci: skip news' label. |
| psf/black | #5937 | check | RULE | unknown (**miss**) | Changelog check: no '(#5937)' line in CHANGES.md and no 'ci: skip news' label. |
| pydantic/pydantic | #14570 | Model corpus (google-genai) | PR | yours (ok) | SyntaxError (unmatched ')') in pydantic/alias_generators.py line the PR changed. |
| pydantic/pydantic | #14571 | Lint 3.12 | PR | yours (ok) | ruff UP007 (use X / Y) errors in test lines the PR added to test_discriminated_union.py. |
| pydantic/pydantic | #14562 | Test macos-latest / pypy3.11 | NOT | unknown (**miss**) | PyPy on macOS hit 'Fatal Python error: Aborted' in json_schema tests; the PR only edits do |
| pydantic/pydantic | #14566 | core / Test on GraalPy graalpy3.13 | PR | unknown (**miss**) | PR's new indent-too-large test panics on GraalPy; the next PR commit changes the indent so |
| pydantic/pydantic | #14603 | Test windows-latest / 3.15 | PR | infra (**miss**) | PR's new discriminated-union test and a missing-sentinel test fail on all Python test jobs |
| pydantic/pydantic | #14610 | core / Test with debug build (3.14) | PR | unknown (**miss**) | docs example output in concepts/types.md changed after the PR's _generate_schema change; a |
| pydantic/pydantic | #14611 | Lint 3.12 | PR | elsewhere (**miss**) | codespell flags 'Nd' in pydantic/json_schema.py lines the PR added. |
| pytest-dev/pytest | #15671 | build (windows-py311) | PR | yours (ok) | PR's new test_cache_reportheader_explicit_dir_with_tox expects a '/'-style path and fails  |
| pytest-dev/pytest | #15676 | package | NOT | unknown (**miss**) | Package built fine; artifact upload finalize got HTML instead of JSON 5 times (GitHub serv |
| pytest-dev/pytest | #15690 | build (ubuntu-py310-unittest-twisted25) | PR | yours (ok) | PR deprecates PluginManager.getplugin; the hypothesis plugin still calls it, so the new de |
| pytest-dev/pytest | #15683 | build (windows-py310-xdist) | PR | yours (ok) | PR's new hint test fails on Windows: expected 'Hint: parent package...' line is not printe |
| pytest-dev/pytest | #15699 | build (ubuntu-py315) | NOT | elsewhere (**miss**) | Only failure is a pexpect timeout in test_pdb_unittest_postmortem (flaky); PR touches tmpd |
| pytest-dev/pytest | #14717 | build (ubuntu-py311) | NOT | unknown (**miss**) | Set up tox step timed out fetching the uv version manifest from raw.githubusercontent.com  |
| pytest-dev/pytest | #15055 | build (windows-py310-xdist) | PR | yours (ok) | PR's new fixtures-per-test test output mismatch ('[autouse]' marker); nearly every test jo |
| python/mypy | #22634 | Test suite with py314-ubuntu, mypyc-comp | PR | yours (ok) | mypyc build self-check fails with arg-type errors in mypy/semanal.py lines the PR changed. |
| python/mypy | #22650 | Test suite with py313-ubuntu, mypyc-comp | PR | yours (ok) | PR's reachability change makes its own check-unreachable-code tests and an abstract test p |
| python/mypy | #22653 | mypyc runtime tests with py313-macos | PR | yours (ok) | mypyc PEP 695 run tests hit INTERNAL ERROR after the PR changed nativeparse/nodes for PEP  |
| python/mypy | #22516 | Test suite with py314-windows-64 | PR | yours (ok) | PR's new daemon test testDaemonChangedSinceCacheAbsolutePath fails on Windows; next PR com |
| python/mypy | #22656 | Test suite with py315-ubuntu, mypyc-comp | PR | yours (ok) | PR's new stubtest test_deprecated_class gets unexpected __init_subclass__/__new__ errors o |
| python/mypy | #22684 | Test suite with py314t-ubuntu, mypyc-com | PR | elsewhere (**miss**) | PR's TypeVar-default inference change alters output of testInferenceContextBothSidesSlack; |
| python/mypy | #22697 | Test suite with py311-ubuntu, mypyc-comp | PR | elsewhere (**miss**) | Incremental native-parser shadow-file tests lose cache data after the PR's build.py cache  |
| tox-dev/tox | #4776 | 🧪 test 3.12 on windows | NOT | yours (**miss**) | Windows test_pip_seeder_debug_redacts_secret_env_vars also failed on base; PR doesn't touc |
| tox-dev/tox | #4778 | 🧪 test 3.14 on windows | NOT | yours (**miss**) | Same Windows pip-seeder redaction test failure that is red on base; fixed on main by #4777 |
| tox-dev/tox | #4782 | 📝 News fragment | RULE | rule (ok) | News fragment validator rejects a hand-written author credit in the PR's changelog fragmen |
