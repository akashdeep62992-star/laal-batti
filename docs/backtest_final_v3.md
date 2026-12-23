# Final test: engine v3 frozen (tag engine-freeze-3), 42 failures from projects it never saw, labelled blind

# Backtest on real failed CI jobs (labels_d.json)

Real failed CI jobs scored: 42 (from 9 public repos)
Labels: {'PR': 22, 'RULE': 8, 'NOT': 12}

| | Correct | Accuracy |
|---|---|---|
| Baseline: "red CI = my fault" | 22/42 | 52% |
| Laal Batti | 26/42 | 62% |

- Not-your-fault and project-rule cases recognised: 11/20 (the baseline gets 0).
- Told "not your fault" when it really was the PR: 0.
- Said "unclear" instead of guessing: 11/42.
- **When it gives a verdict, it is right 26/31 = 84%.** (Baseline when it gives a verdict: always, 52%.)

| Repo | PR | Job | Label | Laal Batti | Note |
|---|---|---|---|---|---|
| aio-libs/aiohttp | #14905 | Lint / sdist | PR | elsewhere (**miss**) | Dependabot mypy bump to 2.5.0 introduced new mypy errors; base branch mypy job was green a |
| aio-libs/aiohttp | #14920 | Backport label added | RULE | main (**miss**) | Labels workflow 'Backport label added' exits 1 because the PR has no backport label. |
| aio-libs/aiohttp | #14924 | Backport label added | RULE | main (**miss**) | Labels workflow 'Backport label added' exits 1 because the PR has no backport label. |
| babel/babel | #18416 | Ensure npm packages exist | RULE | unknown (**miss**) | Ensure-npm-packages-exist gate: the new packages the PR adds must first be created on npm  |
| babel/babel | #18981 | Ensure npm packages exist | RULE | unknown (**miss**) | Ensure-npm-packages-exist gate: new proposal plugin package not yet created on npm, needs  |
| babel/babel | #18987 | Prepublish on Windows | PR | elsewhere (**miss**) | PR's change to rewrite-live-references altered output of explicit-resource-management fixt |
| babel/babel | #18990 | Test on Node.js 8 | PR | yours (ok) | New exec fixtures added by the PR use globalThis, which is undefined on Node 8. |
| babel/babel | #18991 | Test (babel) | PR | yours (ok) | E2E babel tests fail on explicit-resource-management fixtures changed by the PR's transfor |
| dask/dask | #12879 | ubuntu-latest py314 test-ci | PR | unknown (**miss**) | Only failures are the PR's new test test_groupby_sum_mean_inf_and_neg_inf_in_one_group (Ru |
| dask/dask | #12883 | ubuntu-latest py311 test-ci | PR | unknown (**miss**) | Only failure is the PR's new test test_map_blocks_preserves_strings_with_different_chunk_w |
| dask/dask | #12886 | ubuntu-latest mindeps-optional test-ci | PR | unknown (**miss**) | zarr local storage tests in test_array_core.py (touched by the PR) fail on mindeps after t |
| dask/dask | #12920 | nightly | NOT | main (ok) | Upstream nightly job also red on base and all 5 other recent PRs with the same unrelated n |
| dask/dask | #12922 | nightly | NOT | main (ok) | Upstream nightly job red on base and all other recent PRs; same unrelated failures. |
| home-assistant/core | #199584 | Check pylint | PR | yours (ok) | pylint no-name-in-module on the PR's new import of ATTR_OPTIONS from select. |
| home-assistant/core | #191160 | Run tests Python 3.14.10 (tplink_omada) | PR | yours (ok) | tplink_omada config-flow and device tracker tests (PR's own component) fail with assertion |
| home-assistant/core | #189618 | Check pylint on tests | PR | yours (ok) | pylint no-name-in-module on ATTR_GROUP_MEMBERS import in the PR's test file. |
| home-assistant/core | #196985 | Check pylint | PR | elsewhere (**miss**) | Raising google_wifi to bronze enables the has-entity-name pylint check, which the integrat |
| home-assistant/core | #199560 | Check pylint on tests | PR | yours (ok) | pylint warning W7439 in the PR's new test_streaming.py (directly triggers refresh in tests |
| jestjs/jest | #16406 | publish | PR | yours (ok) | tsc build fails: PR's new import of 'tsx' in readConfigFileAndSetRootDir.ts has no module/ |
| jestjs/jest | #16428 | publish | PR | yours (ok) | tsc build fails with unused @ts-expect-error in the file the PR edited. |
| jestjs/jest | #16481 | Static Checks (Lint, Typecheck, Yarn Val | PR | yours (ok) | Typecheck errors (no overload matches) in the PR's processChild.test.ts. |
| jestjs/jest | #16490 | Static Checks (Lint, Typecheck, Yarn Val | PR | yours (ok) | Typecheck errors in Resolution.test.ts, a test file the PR modified. |
| jestjs/jest | #16540 | Windows with shard 4/4 / Node v26.x | PR | yours (ok) | ReferenceError testWithLinkedSyntheticModule not defined in EsmLoader.test.ts, which the P |
| jupyterlab/jupyterlab | #20869 | Integration Tests (chromium - jupyterlab | NOT | unknown (**miss**) | Backport only touches shell scripts; notebook UI integration test failures (timing/navigat |
| jupyterlab/jupyterlab | #20321 | Integration Tests (chromium - jupyterlab | PR | yours (ok) | Menu snapshot mismatch for View>Appearance after the PR adds a collapse-main-menu option;  |
| jupyterlab/jupyterlab | #20899 | all-green | RULE | rule (ok) | All-green aggregator failed only because 'Enforce PR milestone' failed; all code checks su |
| jupyterlab/jupyterlab | #20901 | enforce-milestone | RULE | rule (ok) | Enforce PR milestone: a maintainer must set the milestone. |
| jupyterlab/jupyterlab | #20906 | all-green | PR | rule (**miss**) | All-green failed due to i18n check: the backport changes translatable strings (docs conf.p |
| pydata/xarray | #12128 | mypy-upstream-dev (mypy-upstream) | NOT | yours (**miss**) | mypy against upstream-dev reports 15 errors across 9 files unrelated to the PR's one-line  |
| pydata/xarray | #12137 | macos-latest | test-py315 | NOT | unknown (**miss**) | pixi setup failed fetching a matplotlib conda package (stream/IO error); network hiccup be |
| pydata/xarray | #12109 | ubuntu-latest | test-py315 (flaky) | NOT | main (ok) | py315 flaky job: pydap backend workers crash; also red on base and all 5 other recent PRs. |
| pydata/xarray | #12140 | ubuntu-latest | test-py315 (flaky) | NOT | main (ok) | py315 flaky job: same pydap worker crashes on base and all other recent PRs. |
| pydata/xarray | #12145 | Mypy | PR | yours (ok) | mypy arg-type error at xarray/coding/variables.py:379, the code the PR changed; PR head la |
| python-poetry/poetry | #11368 | Ubuntu (Python 3.15) / pytest | NOT | infra (ok) | Existing test that mocks sys.platform=darwin leaks into sysconfig (_sysconfigdata__darwin) |
| python-poetry/poetry | #11370 | Windows (Python 3.14) / pytest | NOT | flaky (ok) | Only failure is an xdist worker crash in the git HTTP-401 integration test, unrelated to p |
| python-poetry/poetry | #11374 | macOS aarch64 (Python 3.15) / pytest | NOT | flaky (ok) | Integration test failed to clone a GitHub fixture repository; network/outside service. |
| python-poetry/poetry | #11381 | Ubuntu (Python 3.14) / pytest | NOT | yours (**miss**) | Same pre-existing sys.platform mock leak as other PRs; the PR's own later commit fixes tha |
| python-poetry/poetry | #11340 | Windows (Python 3.13) / pytest | PR | yours (ok) | Solver tests in test_solver.py fail with assertion/IncompatibleConstraintsError after the  |
| streamlit/streamlit | #18515 | check-required-labels | RULE | rule (ok) | check-required-labels fails because the PR carries the do-not-merge label. |
| streamlit/streamlit | #18518 | py-unit-tests (3.12) | PR | yours (ok) | ImportError of _remove_session from snowpark, introduced by the PR's snowflake_connection  |
| streamlit/streamlit | #18564 | check-required-labels | RULE | rule (ok) | check-required-labels fails because the PR carries the do-not-merge label. |
| streamlit/streamlit | #18544 | ai-pr-review (gpt-6.2-sol-max) | NOT | unknown (**miss**) | AI PR review job failed because the external model provider rejected the request; outside  |
