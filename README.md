# Laal Batti 🚦

**Your pull request's CI went red. Is it your fault?**

**Live:** https://laal-batti.onrender.com (free hosting: the first visit after a quiet spell can take ~50 s to wake up) · **As a PR bot:** [docs/use-as-a-bot.md](docs/use-as-a-bot.md)

Paste a GitHub pull request link. Laal Batti reads every failing GitHub Actions job, compares the failure with the
files your PR changed and with the same job on the base branch and on other open PRs, and gives each job one light:

| Light | Meaning | What to do |
|---|---|---|
| 🔴 **Red** | Your change broke it: the failure points at files your PR changed | The exact file, line, test and a command to reproduce it locally |
| 🟠 **Amber** | A project rule, not a bug (changelog entry, authors file, milestone, PR title, sign-off) | The rule and how to satisfy it |
| 🟢 **Green** | Not your fault (already broken on main, CI machine or network hiccup, flaky test) | Re-run or wait. Don't rewrite your code |
| ⚪ **Grey** | Unclear: fails in code you did not touch, and nothing proves whose it is | How to check in two minutes |

**Live:** _link after deploy_ · **Track:** DevTools & Code AI · Beyond Limits 2027 · Team Code Tripod

## Why

New open-source contributors lose hours on red CI that has nothing to do with them, or worse, they "fix" a failure
by changing code that was fine. Maintainers then answer the same "is this my fault?" question again and again.
We hit this ourselves while contributing to projects like Airflow, SymPy and OpenTelemetry.

## How it decides (rules first, AI second)

1. **Read** the PR's changed files and its failing jobs' logs (GitHub REST API). Emails and tokens in logs are hidden.
2. **Parse** the failing step: pytest, unittest, SymPy's runner, Jest, Vitest, ruff/flake8, mypy, pyright,
   TypeScript, ESLint, Black, Prettier, pre-commit, Sphinx, plus network, permission, dependency and project-rule signatures.
3. **Decide** with plain rules you can test:
   - the failure points at a changed file (file:line, stack frame, a path or module named in the error) → red;
   - a rule check failed (changelog, authors, milestone, title, DCO, CLA) → amber;
   - the same job is red on the base branch, or on several other recent PRs → green;
   - network, runner, permission or registry failure → green, re-run;
   - fails in code you did not touch and nothing above applies → grey "unclear", with steps to check (we measured that guessing here is a coin flip).
4. **Explain** (optional AI): a model writes three plain sentences (what failed, why, fix). It never picks the light.
   Its answer is **dropped** if it names any file that is not in the log or the PR, and a rule-based text is shown instead.

## Accuracy on real failures

We collected **178 real failed GitHub Actions jobs** from open pull requests in **35 public projects**
(SymPy, Airflow, pandas, matplotlib, astropy, Django, ESLint, Sphinx, FastAPI, Home Assistant, Babel, dask, xarray and others),
with what was known at the time: the log, the PR's files, the same job on the base branch, on other recent PRs, and on the other OS/Python/Node versions of the job.

Each case was labelled **PR / NOT / RULE** by a separate reviewer that never saw Laal Batti's rules or answers,
using the log, the diff and what happened next (later commits, re-runs, maintainer comments).

We worked in rounds, and every round was scored **after** freezing the engine with a git tag:

| Round | Cases | Engine | Baseline "red = my fault" | Laal Batti overall | **Right when it gives a verdict** | Said "not your fault" but it was | Said "unclear" |
|---|---|---|---|---|---|---|---|
| Held-out 1 | 43 | `engine-freeze-1` | 72% | 60% | **87%** (26/30) | 1 | 13 |
| Fresh projects 2 | 39 | `engine-freeze-2` | 33% | 38% | **79%** (15/19) | 1 | 20 |
| **Final, unseen projects** | **42** | `engine-freeze-3` | 52% | 62% | **84%** (26/31) | **0** | 11 |

Read it honestly: when Laal Batti gives a verdict it is right about 5 times in 6, and it rarely tells you a failure is
"not your fault" when it is. It says "unclear" on about a quarter of new projects' failures instead of guessing; new
project rules and new log formats are what it misses most (see the miss lists).

Per-round tables and every miss: [held-out 1](docs/backtest_heldout.md), [fresh 2](docs/backtest_fresh_v2.md),
[final](docs/backtest_final_v3.md), and the tuning set [docs/backtest_dev.md](docs/backtest_dev.md).
Reproduce: `python tools/collect_cases.py` (needs a GitHub token), then `python tools/backtest.py --labels=labels_d.json`
from a checkout of the matching tag.

## Run it

```bash
python -m venv .venv && .venv/Scripts/activate      # Windows; use bin/activate elsewhere
pip install -r requirements-dev.txt
cp .env.example .env    # add a GitHub token (read-only, public repos) and optionally ADAPTION_API_KEY
uvicorn app:app --port 8010
python -m pytest -q
```

## Limits (honest)

- GitHub Actions on public repos only. Other CI (CircleCI, Azure, Buildkite) shows up only as a failing check name.
- Shows the first 6 failing jobs of a PR.
- Log formats outside the parsers above fall back to "could not tell" with the log excerpt.
- "Flaky" is a hint (timeouts, crashed workers), not a proof. Re-run before trusting it.

## Team

**Code Tripod**, Birla Institute of Technology, Mesra

- **Akashdeep** ([@akashdeep62992-star](https://github.com/akashdeep62992-star)), captain: picked the problem,
  directed the build with AI help (see "AI use" below), set up the public repo and the live deployment, tested it on real PRs.
- **Aryan Raj** ([@ARYAN10227](https://github.com/ARYAN10227)): checked 10 of the ground-truth labels by hand against the real PRs and logs.
- **Arka Prabha Bauri** ([@Arzentavis](https://github.com/Arzentavis)): checked 10 of the ground-truth labels by hand against the real PRs and logs.

## AI use

- **In the app:** Adaption's hosted model (`gemma-4-26b-a4b-it`) only rewrites the error in plain words. It never picks the light,
  and its answer is dropped if it names a file that is not in the log or the PR. Without a key, the app still works with rule text.
- **Labels:** the ground-truth labels were made by a separate AI reviewer that never saw the tool, using the log, the diff and what happened next on each PR. Our team then checked a random 20 of them by hand against the PRs and logs and agreed with all 20 ([docs/spot-check.md](docs/spot-check.md)).
- **Building:** an AI coding assistant helped us with research and code. We chose the idea and the scope, and we review and test
  what goes in.
