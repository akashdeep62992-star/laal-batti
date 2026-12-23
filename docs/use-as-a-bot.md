# Use Laal Batti as a PR bot

Add this file to a repository as `.github/workflows/laal-batti.yml`. Change `CI` to the name of your test workflow.

```yaml
name: Laal Batti
on:
  workflow_run:
    workflows: ["CI"]
    types: [completed]
permissions:
  actions: read          # read the failing job logs
  pull-requests: write   # write one comment on the PR
  issues: write
jobs:
  explain:
    if: github.event.workflow_run.conclusion == 'failure' && github.event.workflow_run.event == 'pull_request'
    runs-on: ubuntu-latest
    steps:
      - uses: akashdeep62992-star/laal-batti@main
```

Why `workflow_run`: it runs in the base repository with a token that can comment, even for PRs from forks,
and Laal Batti never checks out or runs the PR's code. It only reads logs and file names through the API.

The bot keeps **one** comment per PR (marked `<!-- laal-batti -->`) and edits it on later failures instead of adding new ones.
