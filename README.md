# Laal Batti 🚦

**Your pull request's CI went red. Is it your fault?**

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

We collected **98 real failed GitHub Actions jobs** from open pull requests in 18 public projects
(SymPy, Airflow, pandas, matplotlib, astropy, OpenTelemetry, Superset, Vite, Prettier, Mongoose, transformers, pytest, mypy and others),
with what was known at the time: the log, the PR's files, the same job on the base branch and on other recent PRs.

Each case was labelled **PR / NOT / RULE** by a separate reviewer that never saw Laal Batti's rules or answers,
using the log, the diff and what happened next (later commits, re-runs, maintainer comments).
We tuned the rules on the first 55 cases, **froze the engine** (git tag `engine-freeze-1`), and only then scored the other 43.

_Held-out score: filled after scoring._

Full per-case tables: [docs/backtest.md](docs/backtest.md).
Reproduce: `python tools/collect_cases.py` (needs a GitHub token) then `python tools/backtest.py`.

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

_Filled at the end with what each person really did._

## AI use

- **In the app:** Adaption's hosted model (`gemma-4-26b-a4b-it`) only rewrites the error in plain words. It never picks the light,
  and its answer is dropped if it names a file that is not in the log or the PR. Without a key, the app still works with rule text.
- **Labels:** the ground-truth labels were made by a separate AI reviewer, blind to the tool, and spot-checked by our team.
- **Building:** an AI coding assistant helped us with research and code. We chose the idea and the scope, and we review and test
  what goes in.
