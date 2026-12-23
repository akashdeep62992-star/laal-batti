# Backtest on real failed CI jobs

Real failed CI jobs scored: 54 (from 11 public repos)
Labels: {'PR': 28, 'NOT': 20, 'RULE': 6}

| | Correct | Accuracy |
|---|---|---|
| Baseline: "red CI = my fault" | 28/54 | 52% |
| Laal Batti | 40/54 | 74% |

- Not-your-fault and project-rule cases recognised: 17/26 (the baseline gets 0).
- Told "not your fault" when it really was the PR: 1.
- Said "unclear" instead of guessing: 11/54.
- **When it gives a verdict, it is right 40/43 = 93%.** (Baseline when it gives a verdict: always, 52%.)

| Repo | PR | Job | Label | Laal Batti | Note |
|---|---|---|---|---|---|
| Automattic/mongoose | #16823 | Test Typescript Types (TypeScript 7.0.2, | PR | yours (ok) | TS2345 errors in test/types/schema.test.ts lines testing castFunction types the PR added |
| Automattic/mongoose | #16795 | Test Typescript Types (TypeScript 7.0.2, | PR | elsewhere (**miss**) | Model.namespace type dropped during PR's merge of 10.0; next commit 'add back Model.namesp |
| Automattic/mongoose | #16842 | Lint JS-Files | PR | yours (ok) | eslint no-redeclare 'dollarPrefixedAliases' in test/types/document.test.ts which the PR ed |
| Automattic/mongoose | #16803 | Lint JS-Files | PR | yours (ok) | eslint no-trailing-spaces in two test files the PR edited |
| Automattic/mongoose | #16865 | Node 22 MongoDB 9.0.2 OS ubuntu-24.04 | PR | yours (ok) | assertion in test/helpers/aggregate.test.js (PR-edited) on discriminator $match the PR cha |
| apache/airflow | #79624 | Provider distributions tests / Compat 3. | PR | yours (ok) | ecs executor test broke from PR's autospec on Stats mock; next commit 'fix' reverts autosp |
| apache/airflow | #79607 | Postgres tests: providers / DB-prov:Post | PR | yours (ok) | test_postgres.py (edited by PR adding mock specs) failed 'expected call not found'; follow |
| apache/airflow | #79455 | Low dep tests: providers / prov:LowestDe | NOT | elsewhere (**miss**) | docs-only PR; failure is databricks test_unity_mcp in LowestDeps job, same failure in unre |
| apache/airflow | #79647 | Low dep tests: providers / prov:LowestDe | NOT | elsewhere (**miss**) | PR edits common.ai tests; failure is databricks test_unity_mcp in LowestDeps, same failure |
| apache/airflow | #79330 | Source release builds cleanly | NOT | infra (ok) | gradle wrapper download timed out (SocketTimeout in Install.forceFetch), network |
| apache/airflow | #79631 | CI image checks / Static checks | NOT | elsewhere (**miss**) | check-default-configuration crashed on segment provider get_provider_info AttributeError;  |
| apache/airflow | #79657 | Source release builds cleanly | PR | yours (ok) | source tarball verify: PR-added java-sdk/AGENTS.md is export-ignored so tarball differs fr |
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
| huggingface/transformers | #52324 | pr-ci / Check repository consistency | PR | yours (ok) | repo consistency check wants zonos3_small_wave_encoder auto mapping entries for the PR's n |
| huggingface/transformers | #52325 | pr-ci / tests_generate / tests_generate  | NOT | elsewhere (**miss**) | only failure is zonos3_small test_generate_continue_from_cache; PR changes wav2vec2-family |
| matplotlib/matplotlib | #32831 | Prevent Merging | RULE | rule (ok) | 'Do Not Merge' workflow fails because PR carries a blocking label (needs comment/discussio |
| matplotlib/matplotlib | #32834 | conda-forge: Python 3.12 on windows-2022 | NOT | main (ok) | setuptools_scm failed in meson build on Windows conda; base branch failing and 4/5 other P |
| matplotlib/matplotlib | #30648 | Python 3.12 on macos-15 | NOT | flaky (ok) | all 8 failures are PyQt5 interactive-backend subprocess tests on macOS; PR changes inset c |
| matplotlib/matplotlib | #32816 | Python 3.14 on macos-26 | NOT | flaky (ok) | all failures are PyQt5 interactive-backend subprocess tests; PR changes FixedLocator |
| matplotlib/matplotlib | #32844 | Python 3.14 on ubuntu-24.04 | NOT | flaky (ok) | PyQt5 interactive-backend failures on ubuntu; PR only touches macOS legacy backend; 2/5 ot |
| matplotlib/matplotlib | #32705 | Python 3.12 on ubuntu-22.04 | NOT | flaky (ok) | PyQt5 interactive-backend failures; PR changes 3D tick direction; 3/5 other PRs red |
| matplotlib/matplotlib | #32848 | precommit | PR | elsewhere (**miss**) | ruff E501 line too long in blitting.py:90, the docstring the PR added |
| open-telemetry/opentelemetry-python-contrib | #5465 | misc / generate | PR | yours (ok) | generate check: bootstrap_gen.py out of date because the bump changed the django requireme |
| open-telemetry/opentelemetry-python-contrib | #5384 | misc / docs | PR | yours (ok) | setuptools bump to 84 removed pkg_resources; docs autodoc import of pyramid fails with No  |
| open-telemetry/opentelemetry-python-contrib | #5268 | misc / docker-tests | PR | yours (ok) | celery docker test sees extra error.type attribute, which this PR starts recording |
| open-telemetry/opentelemetry-python-contrib | #5385 | misc / typecheck | NOT | yours (**miss**) | uv could not resolve: core main (1.47 dev) vs release-branch 0.66b3 pins; passed on an emp |
| open-telemetry/opentelemetry-python-contrib | #5543 | changelog | RULE | rule (ok) | changelog job: no .changelog fragment for this PR |
| open-telemetry/opentelemetry-python-contrib | #5544 | changelog | RULE | rule (ok) | changelog job: no .changelog fragment; next commit 'Add changelog entry' adds .changelog/5 |
| pandas-dev/pandas | #73189 | cleanup | NOT | infra (ok) | post-close cache cleanup job got HTTP 403 deleting caches (token permission), unrelated to |
| pandas-dev/pandas | #73171 | Linux-Musl | PR | yours (ok) | SyntaxError non-printable U+00A0 in pandas/core/indexes/base.py:9199, a file the PR edited |
| prettier/prettier | #20850 | Run automated fix / Run automated fix | PR | yours (ok) | autofix.ci had to regenerate flow-estree.d.ts header for the flow-parser version this PR b |
| prettier/prettier | #20851 | Browser(firefox) on Linux | PR | yours (ok) | format snapshot/test failures after the Oxc parser bump; next commit 'Fix tests' updates o |
| sympy/sympy | #31894 | Build Docs | PR | yours (ok) | Sphinx ref warning in find_simple_recurrence docstring in guess.py, which the PR edited |
| sympy/sympy | #31473 | Test group 1 | PR | yours (ok) | test_curve_normalized fails with unexpanded 2*(2*s-3), direct result of removing 2-arg Mul |
| sympy/sympy | #31868 | Test group 1 | NOT | main (ok) | only failure is test_is_convex_periodic, which also failed on master Pyodide runs at that  |
| sympy/sympy | #31935 | Check Authors | RULE | rule (ok) | Check Authors: bin/mailmap_check.py says author lines must be added to .mailmap |
| sympy/sympy | #31936 | Check Authors | RULE | rule (ok) | Check Authors: bin/mailmap_check.py says author lines must be added to .mailmap |
| sympy/sympy | #31937 | Code Quality | PR | yours (ok) | ruff F821 undefined name G in sympy/physics/hep/gamma_matrices.py, the only file the PR ed |
| sympy/sympy | #31938 | Code Quality | PR | yours (ok) | ruff W292 no newline at end of sympy/solvers/tests/test_solvers.py, which the PR edited |
| vitejs/vite | #23556 | Build&Test: node-26, ubuntu-latest | NOT | elsewhere (**miss**) | server-runtime.spec.ts SSR asset URL assertion fails; PR only touches preview.ts compressi |
| vitejs/vite | #24578 | Lint: node-26, ubuntu-latest | PR | yours (ok) | oxfmt diff on the PR's own .changeset file (line endings), format check fails |
| vitejs/vite | #22393 | Lint: node-26, ubuntu-latest | PR | unknown (**miss**) | build regenerated packages/vite/LICENSE.md adding cssesc, pulled in by the PR; next commit |
| vitejs/vite | #23772 | Build&Test: node-22, ubuntu-latest | NOT | elsewhere (**miss**) | assets playground new URL tests lost page context (navigation) only on node-22 serve; othe |
| vitejs/vite | #24579 | Build&Test: node-20, ubuntu-latest | PR | unknown (**miss**) | 63 failed suites in bundled-dev serve on all 6 OS/node jobs after PR refactors bundled-dev |
| vitejs/vite | #24560 | Build&Test: node-22, ubuntu-latest | NOT | elsewhere (**miss**) | assets playground new URL tests failing only on node-22 serve; other 5 jobs green; same fl |
