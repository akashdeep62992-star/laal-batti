# Backtest on real failed CI jobs (labels_dev.json)

Real failed CI jobs scored: 136 (from 26 public repos)
Labels: {'PR': 72, 'NOT': 49, 'RULE': 15}

| | Correct | Accuracy |
|---|---|---|
| Baseline: "red CI = my fault" | 72/136 | 53% |
| Laal Batti | 106/136 | 78% |

- Not-your-fault and project-rule cases recognised: 45/64 (the baseline gets 0).
- Told "not your fault" when it really was the PR: 3.
- Said "unclear" instead of guessing: 21/136.
- **When it gives a verdict, it is right 106/115 = 92%.** (Baseline when it gives a verdict: always, 53%.)

| Repo | PR | Job | Label | Laal Batti | Note |
|---|---|---|---|---|---|
| Automattic/mongoose | #16823 | Test Typescript Types (TypeScript 7.0.2, | PR | yours (ok) | TS2345 errors in test/types/schema.test.ts lines testing castFunction types the PR added |
| Automattic/mongoose | #16795 | Test Typescript Types (TypeScript 7.0.2, | PR | elsewhere (**miss**) | Model.namespace type dropped during PR's merge of 10.0; next commit 'add back Model.namesp |
| Automattic/mongoose | #16842 | Lint JS-Files | PR | yours (ok) | eslint no-redeclare 'dollarPrefixedAliases' in test/types/document.test.ts which the PR ed |
| Automattic/mongoose | #16803 | Lint JS-Files | PR | yours (ok) | eslint no-trailing-spaces in two test files the PR edited |
| Automattic/mongoose | #16865 | Node 22 MongoDB 9.0.2 OS ubuntu-24.04 | PR | yours (ok) | assertion in test/helpers/aggregate.test.js (PR-edited) on discriminator $match the PR cha |
| Textualize/textual | #6743 | build (windows-latest, 3.11) | NOT | yours (**miss**) | Pre-existing tab-underline animation timing test failed on one Windows job only; unrelated |
| Textualize/textual | #6756 | build (ubuntu-latest, 3.9) | NOT | infra (ok) | Python 3.9 not available on the Ubuntu 26.04 runner image; the PR's first commit (markdown |
| apache/airflow | #79624 | Provider distributions tests / Compat 3. | PR | yours (ok) | ecs executor test broke from PR's autospec on Stats mock; next commit 'fix' reverts autosp |
| apache/airflow | #79607 | Postgres tests: providers / DB-prov:Post | PR | yours (ok) | test_postgres.py (edited by PR adding mock specs) failed 'expected call not found'; follow |
| apache/airflow | #79455 | Low dep tests: providers / prov:LowestDe | NOT | elsewhere (**miss**) | docs-only PR; failure is databricks test_unity_mcp in LowestDeps job, same failure in unre |
| apache/airflow | #79647 | Low dep tests: providers / prov:LowestDe | NOT | elsewhere (**miss**) | PR edits common.ai tests; failure is databricks test_unity_mcp in LowestDeps, same failure |
| apache/airflow | #79330 | Source release builds cleanly | NOT | infra (ok) | gradle wrapper download timed out (SocketTimeout in Install.forceFetch), network |
| apache/airflow | #79631 | CI image checks / Static checks | NOT | elsewhere (**miss**) | check-default-configuration crashed on segment provider get_provider_info AttributeError;  |
| apache/airflow | #79657 | Source release builds cleanly | PR | yours (ok) | source tarball verify: PR-added java-sdk/AGENTS.md is export-ignored so tarball differs fr |
| apache/iceberg-python | #4777 | lint-and-unit-test (3.13) | PR | yours (ok) | PR's new test leaked an unclosed sqlite catalog (ResourceWarning); next PR commit closes t |
| apache/iceberg-python | #4911 | lint-and-unit-test (3.13) | PR | yours (ok) | Failing test hits ValueError in partition inference the PR rewrote; follow-up commit fixes |
| apache/iceberg-python | #4901 | docs | PR | unknown (**miss**) | mkdocs could not import upsert_util after the PR's merge left a duplicate function signatu |
| apache/iceberg-python | #4969 | lint-and-unit-test (3.11) | PR | yours (ok) | mypy 'unreachable' errors in tests/catalog/test_rest_auth.py, a file the PR edits. |
| apache/iceberg-python | #4989 | lint-and-unit-test (3.11) | PR | yours (ok) | mypy call-arg errors in tests/expressions/test_literals.py lines the PR added. |
| apache/superset | #48446 | babel-extract | PR | yours (ok) | messages.pot (edited by PR) still has 'Date arithmetic out of range' which PR removed from |
| apache/superset | #48445 | unit-tests-required | PR | yours (ok) | 100% coverage gate: uncovered lines 5335-5390 in parse.py fall in the block the PR added |
| apache/superset | #48450 | unit-tests-required | PR | yours (ok) | test_tool_error_text flags execute_sql.py:126 ex.message, the file and handler the PR chan |
| apache/superset | #47939 | pre-commit (current) | PR | yours (ok) | mypy list-item error in tests/unit_tests/models/helpers_test.py:9083, a file the PR edited |
| apache/superset | #48406 | sharded-frontend-tests (6) | NOT | infra (ok) | runner received shutdown signal (exit 143) mid test run; all visible tests PASS |
| apache/superset | #48411 | Build (PR trigger) | NOT | main (ok) | docs yarn typecheck errors in GitHubButton/Card files not touched; same job red on 5/5 oth |
| apache/superset | #46855 | Build (PR trigger) | NOT | main (ok) | docs yarn typecheck errors in GitHubButton/Card files not touched; same job red on 5/5 oth |
| astropy/astropy | #21139 | allowed_failures / (Allowed Failure) Pyt | NOT | yours (**miss**) | remote-data name_resolve tests timed out reaching Sesame servers; same job failing on base |
| astropy/astropy | #21149 | allowed_failures / (Allowed Failure) Pyt | PR | main (**miss**) | segfault in hcompress compressed-image test after PR upgraded CFITSIO hdecompress code; ne |
| astropy/astropy | #21148 | milestone_checker | RULE | rule (ok) | milestone_checker: a maintainer needs to set the milestone |
| django/django | #22480 | black | PR | yours (ok) | black would reformat tests/expressions/tests.py, a file the PR modified. |
| django/django | #22481 | Windows, SQLite, Python 3.15 | PR | yours (ok) | The PR's own new test file_storage.test_prp_hardening fails on Windows (file mode 438 != 3 |
| django/django | #21405 | Windows, SQLite, Python 3.15 | PR | yours (ok) | Assertion on catalog count (7 != 5) that the PR added to i18n tests fails on Windows. |
| django/django | #22497 | check-commit-suffix | NOT | infra (ok) | actions/checkout could not connect to github.com (network failure). |
| django/django | #22520 | check-commit-suffix | RULE | rule (ok) | Commit message check: commit subject does not end with a period. |
| eslint/eslint | #21714 | Verify Files | NOT | main (ok) | Lint error in source-code.js untouched by this codeql-action bump; same job failing on bas |
| eslint/eslint | #21709 | Test Ecosystem Plugin (eslint-plugin-uni | PR | main (**miss**) | PR bumped the pinned eslint-plugin-unicorn commit and that plugin's tests failed; main wit |
| eslint/eslint | #21718 | Verify Files | PR | yours (ok) | JSDoc lint errors in lib/eslint/eslint-helpers.js which the PR changed. |
| eslint/eslint | #21725 | Test (ubuntu-latest, 24.x, --experimenta | NOT | elsewhere (**miss**) | Docs-only PR; no-invalid-this tests fail with a TS parsing error under --experimental-tran |
| eslint/eslint | #21727 | Test (ubuntu-latest, 24.x, --experimenta | NOT | elsewhere (**miss**) | Same no-invalid-this parsing failure under Node --experimental-transform-types as other PR |
| fastapi/fastapi | #16977 | coverage-combine | PR | yours (ok) | Coverage fell below 100% because of uncovered lines 160-161 in fastapi/dependencies/utils. |
| fastapi/fastapi | #16985 | test-redistribute | NOT | elsewhere (**miss**) | Telemetry conftest import fails on an opentelemetry 1.46 DeprecationWarning (new upstream  |
| fastapi/fastapi | #16990 | test-redistribute | NOT | elsewhere (**miss**) | Same opentelemetry sdk._logs DeprecationWarning breaking conftest import in the sdist test |
| fastapi/fastapi | #16998 | coverage-combine | PR | yours (ok) | Coverage under 100% due to an uncovered line in fastapi/routing.py, which the PR modified  |
| fastapi/fastapi | #17001 | benchmark | PR | yours (ok) | The new dynamic-prefix benchmarks added by the PR timed out; the next commit gave them mor |
| huggingface/transformers | #51279 | pr-ci / Check code quality | PR | yours (ok) | ty type check: too many positional args at cache.py:577, code in the PR's changed file. |
| huggingface/transformers | #51043 | pr-ci / tests_non_model / tests_non_mode | PR | unknown (**miss**) | CB tests fail loading kernels-community/sampling (401/not found), a hub kernel the PR's hu |
| huggingface/transformers | #50115 | pr-ci / Check repository consistency | PR | yours (ok) | check_auto: auto_mappings.py not regenerated for the PR's new yue2_head config. |
| huggingface/transformers | #49882 | pr-ci / Check code quality | PR | yours (ok) | ruff format would reformat tests/quantization/finegrained_fp8/test_fp8.py, which the PR ed |
| huggingface/transformers | #52321 | pr-ci / tests_generate / tests_generate  | NOT | unknown (**miss**) | Only failure is zonos3_small generate-from-cache shape off by one; PR only touches DeepSee |
| huggingface/transformers | #52324 | pr-ci / Check repository consistency | PR | yours (ok) | repo consistency check wants zonos3_small_wave_encoder auto mapping entries for the PR's n |
| huggingface/transformers | #52325 | pr-ci / tests_generate / tests_generate  | NOT | unknown (**miss**) | only failure is zonos3_small test_generate_continue_from_cache; PR changes wav2vec2-family |
| langchain-ai/langchain | #42532 | lint (libs/text-splitters, 3.11) / Pytho | PR | yours (ok) | ruff FBT001 in the test function the PR added to test_text_splitters.py. |
| langchain-ai/langchain | #42542 | validate format | RULE | rule (ok) | PR title lint: no conventional-commit release type in the title. |
| langchain-ai/langchain | #42558 | validate format | RULE | rule (ok) | PR title lint: unknown release type 'core' in the title. |
| langchain-ai/langchain | #42597 | validate squash-merge has no banned trai | RULE | rule (ok) | PR trailer lint: PR title/body contains a banned AI co-author/generated-with trailer. |
| langchain-ai/langchain | #42601 | lint (libs/core, 3.15) / Python 3.15 | PR | yours (ok) | mypy 'Statement is unreachable' in test_runnable.py, the test file the PR changed. |
| matplotlib/matplotlib | #32831 | Prevent Merging | RULE | rule (ok) | 'Do Not Merge' workflow fails because PR carries a blocking label (needs comment/discussio |
| matplotlib/matplotlib | #32834 | conda-forge: Python 3.12 on windows-2022 | NOT | main (ok) | setuptools_scm failed in meson build on Windows conda; base branch failing and 4/5 other P |
| matplotlib/matplotlib | #30648 | Python 3.12 on macos-15 | NOT | flaky (ok) | all 8 failures are PyQt5 interactive-backend subprocess tests on macOS; PR changes inset c |
| matplotlib/matplotlib | #32816 | Python 3.14 on macos-26 | NOT | flaky (ok) | all failures are PyQt5 interactive-backend subprocess tests; PR changes FixedLocator |
| matplotlib/matplotlib | #32844 | Python 3.14 on ubuntu-24.04 | NOT | flaky (ok) | PyQt5 interactive-backend failures on ubuntu; PR only touches macOS legacy backend; 2/5 ot |
| matplotlib/matplotlib | #32705 | Python 3.12 on ubuntu-22.04 | NOT | flaky (ok) | PyQt5 interactive-backend failures; PR changes 3D tick direction; 3/5 other PRs red |
| matplotlib/matplotlib | #32848 | precommit | PR | yours (ok) | ruff E501 line too long in blitting.py:90, the docstring the PR added |
| networkx/networkx | #9092 | prerelease (ubuntu, prerelease-py315) | NOT | main (ok) | SciPy/NumPy prerelease FutureWarning about np.random.seed fails test_hits; unrelated to th |
| networkx/networkx | #9154 | prerelease (ubuntu, prerelease-py314) | NOT | main (ok) | SciPy/NumPy prerelease FutureWarning about np.random.seed fails test_hits; unrelated to th |
| networkx/networkx | #9145 | prerelease (ubuntu, prerelease-py314) | NOT | main (ok) | SciPy/NumPy prerelease FutureWarning about np.random.seed fails test_hits; unrelated to th |
| networkx/networkx | #9158 | prerelease (ubuntu, prerelease-py313) | NOT | main (ok) | SciPy/NumPy prerelease FutureWarning about np.random.seed fails test_hits; unrelated to th |
| networkx/networkx | #9159 | prerelease (ubuntu, prerelease-py313) | NOT | main (ok) | SciPy/NumPy prerelease FutureWarning about np.random.seed fails test_hits; unrelated to th |
| open-telemetry/opentelemetry-python-contrib | #4178 | misc / precommit | PR | yours (ok) | pre-commit ruff fixed unsorted/deprecated imports and reformatted package.py, a file the P |
| open-telemetry/opentelemetry-python-contrib | #5465 | misc / generate | PR | yours (ok) | generate check: bootstrap_gen.py out of date because the bump changed the django requireme |
| open-telemetry/opentelemetry-python-contrib | #5384 | misc / docs | PR | yours (ok) | setuptools bump to 84 removed pkg_resources; docs autodoc import of pyramid fails with No  |
| open-telemetry/opentelemetry-python-contrib | #5268 | misc / docker-tests | PR | yours (ok) | celery docker test sees extra error.type attribute, which this PR starts recording |
| open-telemetry/opentelemetry-python-contrib | #5385 | misc / typecheck | NOT | yours (**miss**) | uv could not resolve: core main (1.47 dev) vs release-branch 0.66b3 pins; passed on an emp |
| open-telemetry/opentelemetry-python-contrib | #5543 | changelog | RULE | rule (ok) | changelog job: no .changelog fragment for this PR |
| open-telemetry/opentelemetry-python-contrib | #5544 | changelog | RULE | rule (ok) | changelog job: no .changelog fragment; next commit 'Add changelog entry' adds .changelog/5 |
| pandas-dev/pandas | #71106 | Pyodide build | PR | yours (ok) | PR's new test_numeric_only_includes_bool raises NameError (pa_version_under20p0 not import |
| pandas-dev/pandas | #72023 | Pyodide build | PR | yours (ok) | PR's new test_deferred_take concurrency tests start threads, which fail on Pyodide (can't  |
| pandas-dev/pandas | #72893 | Linux-32-bit | PR | yours (ok) | PR's new test_add_datetimeindex_near_bounds raises OutOfBoundsDatetime on the 32-bit build |
| pandas-dev/pandas | #73183 | cleanup | NOT | infra (ok) | Post-close cache cleanup job got HTTP 403 from the GitHub cache API (token permission); un |
| pandas-dev/pandas | #71151 | Linux-Musl | NOT | infra (ok) | Checkout failed: refs/pull/71151/merge gone because the PR was closed seconds before the j |
| pandas-dev/pandas | #73189 | cleanup | NOT | infra (ok) | post-close cache cleanup job got HTTP 403 deleting caches (token permission), unrelated to |
| pandas-dev/pandas | #73171 | Linux-Musl | PR | yours (ok) | SyntaxError non-printable U+00A0 in pandas/core/indexes/base.py:9199, a file the PR edited |
| prettier/prettier | #20850 | Run automated fix / Run automated fix | PR | yours (ok) | autofix.ci had to regenerate flow-estree.d.ts header for the flow-parser version this PR b |
| prettier/prettier | #20851 | Browser(firefox) on Linux | PR | yours (ok) | format snapshot/test failures after the Oxc parser bump; next commit 'Fix tests' updates o |
| psf/black | #5926 | lint | PR | yours (ok) | pre-commit reflowed the PR's own new CHANGES.md entry (line wrap formatting). |
| psf/black | #5938 | check | RULE | rule (ok) | Changelog check: no '(#5938)' line in CHANGES.md and no 'ci: skip news' label. |
| psf/black | #5937 | check | RULE | rule (ok) | Changelog check: no '(#5937)' line in CHANGES.md and no 'ci: skip news' label. |
| pydantic/pydantic | #14570 | Model corpus (google-genai) | PR | yours (ok) | SyntaxError (unmatched ')') in pydantic/alias_generators.py line the PR changed. |
| pydantic/pydantic | #14571 | Lint 3.12 | PR | yours (ok) | ruff UP007 (use X / Y) errors in test lines the PR added to test_discriminated_union.py. |
| pydantic/pydantic | #14562 | Test macos-latest / pypy3.11 | NOT | unknown (**miss**) | PyPy on macOS hit 'Fatal Python error: Aborted' in json_schema tests; the PR only edits do |
| pydantic/pydantic | #14566 | core / Test on GraalPy graalpy3.13 | PR | yours (ok) | PR's new indent-too-large test panics on GraalPy; the next PR commit changes the indent so |
| pydantic/pydantic | #14603 | Test windows-latest / 3.15 | PR | infra (**miss**) | PR's new discriminated-union test and a missing-sentinel test fail on all Python test jobs |
| pydantic/pydantic | #14610 | core / Test with debug build (3.14) | PR | elsewhere (**miss**) | docs example output in concepts/types.md changed after the PR's _generate_schema change; a |
| pydantic/pydantic | #14611 | Lint 3.12 | PR | yours (ok) | codespell flags 'Nd' in pydantic/json_schema.py lines the PR added. |
| pypa/pip | #14540 | Check PR template | RULE | rule (ok) | PR checklist check: required pip PR checklist missing from the PR body. |
| pypa/pip | #14541 | Check PR template | RULE | rule (ok) | PR checklist check: CONTRIBUTING.md checkbox not ticked. |
| pytest-dev/pytest | #15671 | build (windows-py311) | PR | yours (ok) | PR's new test_cache_reportheader_explicit_dir_with_tox expects a '/'-style path and fails  |
| pytest-dev/pytest | #15676 | package | NOT | infra (ok) | Package built fine; artifact upload finalize got HTML instead of JSON 5 times (GitHub serv |
| pytest-dev/pytest | #15690 | build (ubuntu-py310-unittest-twisted25) | PR | yours (ok) | PR deprecates PluginManager.getplugin; the hypothesis plugin still calls it, so the new de |
| pytest-dev/pytest | #15683 | build (windows-py310-xdist) | PR | yours (ok) | PR's new hint test fails on Windows: expected 'Hint: parent package...' line is not printe |
| pytest-dev/pytest | #15699 | build (ubuntu-py315) | NOT | flaky (ok) | Only failure is a pexpect timeout in test_pdb_unittest_postmortem (flaky); PR touches tmpd |
| pytest-dev/pytest | #14717 | build (ubuntu-py311) | NOT | unknown (**miss**) | Set up tox step timed out fetching the uv version manifest from raw.githubusercontent.com  |
| pytest-dev/pytest | #15055 | build (windows-py310-xdist) | PR | yours (ok) | PR's new fixtures-per-test test output mismatch ('[autouse]' marker); nearly every test jo |
| python/mypy | #22634 | Test suite with py314-ubuntu, mypyc-comp | PR | yours (ok) | mypyc build self-check fails with arg-type errors in mypy/semanal.py lines the PR changed. |
| python/mypy | #22650 | Test suite with py313-ubuntu, mypyc-comp | PR | yours (ok) | PR's reachability change makes its own check-unreachable-code tests and an abstract test p |
| python/mypy | #22653 | mypyc runtime tests with py313-macos | PR | yours (ok) | mypyc PEP 695 run tests hit INTERNAL ERROR after the PR changed nativeparse/nodes for PEP  |
| python/mypy | #22516 | Test suite with py314-windows-64 | PR | yours (ok) | PR's new daemon test testDaemonChangedSinceCacheAbsolutePath fails on Windows; next PR com |
| python/mypy | #22656 | Test suite with py315-ubuntu, mypyc-comp | PR | yours (ok) | PR's new stubtest test_deprecated_class gets unexpected __init_subclass__/__new__ errors o |
| python/mypy | #22684 | Test suite with py314t-ubuntu, mypyc-com | PR | elsewhere (**miss**) | PR's TypeVar-default inference change alters output of testInferenceContextBothSidesSlack; |
| python/mypy | #22697 | Test suite with py311-ubuntu, mypyc-comp | PR | elsewhere (**miss**) | Incremental native-parser shadow-file tests lose cache data after the PR's build.py cache  |
| scikit-image/scikit-image | #8463 | build-windows-cp3.12 | NOT | infra (ok) | 'unzip: command not found' on the Windows runner while installing ccache; same on base and |
| scikit-image/scikit-image | #8467 | macos-latest-cp3.12 | NOT | unknown (**miss**) | pip could not resolve files.pythonhosted.org on the macOS runner (network). |
| scikit-image/scikit-image | #8466 | build-windows-cp3.12 | NOT | infra (ok) | 'unzip: command not found' on the Windows runner installing ccache; base branch failing to |
| scikit-image/scikit-image | #8285 | test-linux-cp3.12-pre / linux-cp3.12-pre | NOT | yours (**miss**) | Prerelease job: NumPy RNG FutureWarning and SciPy SparseEfficiencyWarning across unrelated |
| scikit-image/scikit-image | #7977 | windows-cp3.14-default | NOT | elsewhere (**miss**) | Windows runner toolchain mismatch: MSVC STL requires Clang 22 but clang 20 is installed; C |
| sphinx-doc/sphinx | #14967 | docs-lint | PR | yours (ok) | sphinx-lint line-too-long in doc/usage/advanced/intl.rst, the file the PR edited. |
| sphinx-doc/sphinx | #14896 | Docutils HEAD | NOT | yours (**miss**) | Only the Docutils HEAD job fails, in test_html5_rubric which the toctree PR did not touch  |
| sphinx-doc/sphinx | #14974 | pyrefly | PR | yours (ok) | pyrefly bad-argument-type in the test the PR added to test_ext_autosummary.py. |
| sphinx-doc/sphinx | #14981 | Python 3.16 (free-threaded) | NOT | yours (**miss**) | Linkcheck test got 'timeout' instead of 'redirected' on one job; flaky network-timing test |
| sphinx-doc/sphinx | #14980 | ty | PR | yours (ok) | ty no-matching-overload error in tests/test_extensions/test_ext_graphviz.py, which the PR  |
| sympy/sympy | #31894 | Build Docs | PR | yours (ok) | Sphinx ref warning in find_simple_recurrence docstring in guess.py, which the PR edited |
| sympy/sympy | #31473 | Test group 1 | PR | yours (ok) | test_curve_normalized fails with unexpanded 2*(2*s-3), direct result of removing 2-arg Mul |
| sympy/sympy | #31868 | Test group 1 | NOT | main (ok) | only failure is test_is_convex_periodic, which also failed on master Pyodide runs at that  |
| sympy/sympy | #31935 | Check Authors | RULE | rule (ok) | Check Authors: bin/mailmap_check.py says author lines must be added to .mailmap |
| sympy/sympy | #31936 | Check Authors | RULE | rule (ok) | Check Authors: bin/mailmap_check.py says author lines must be added to .mailmap |
| sympy/sympy | #31937 | Code Quality | PR | yours (ok) | ruff F821 undefined name G in sympy/physics/hep/gamma_matrices.py, the only file the PR ed |
| sympy/sympy | #31938 | Code Quality | PR | yours (ok) | ruff W292 no newline at end of sympy/solvers/tests/test_solvers.py, which the PR edited |
| tox-dev/tox | #4776 | 🧪 test 3.12 on windows | NOT | main (ok) | Windows test_pip_seeder_debug_redacts_secret_env_vars also failed on base; PR doesn't touc |
| tox-dev/tox | #4778 | 🧪 test 3.14 on windows | NOT | main (ok) | Same Windows pip-seeder redaction test failure that is red on base; fixed on main by #4777 |
| tox-dev/tox | #4782 | 📝 News fragment | RULE | rule (ok) | News fragment validator rejects a hand-written author credit in the PR's changelog fragmen |
| vitejs/vite | #23556 | Build&Test: node-26, ubuntu-latest | NOT | flaky (ok) | server-runtime.spec.ts SSR asset URL assertion fails; PR only touches preview.ts compressi |
| vitejs/vite | #24578 | Lint: node-26, ubuntu-latest | PR | yours (ok) | oxfmt diff on the PR's own .changeset file (line endings), format check fails |
| vitejs/vite | #22393 | Lint: node-26, ubuntu-latest | PR | unknown (**miss**) | build regenerated packages/vite/LICENSE.md adding cssesc, pulled in by the PR; next commit |
| vitejs/vite | #23772 | Build&Test: node-22, ubuntu-latest | NOT | flaky (ok) | assets playground new URL tests lost page context (navigation) only on node-22 serve; othe |
| vitejs/vite | #24579 | Build&Test: node-20, ubuntu-latest | PR | unknown (**miss**) | 63 failed suites in bundled-dev serve on all 6 OS/node jobs after PR refactors bundled-dev |
| vitejs/vite | #24560 | Build&Test: node-22, ubuntu-latest | NOT | flaky (ok) | assets playground new URL tests failing only on node-22 serve; other 5 jobs green; same fl |
