# slopbouncer

A GitHub Action that looks at new pull requests and issues and flags the
low-effort ones before you spend your evening reviewing them.

It doesn't close anything and it doesn't ban anyone. It adds a label and
leaves a short, polite comment explaining what's missing, so the author can
fix it and you can decide what to do.

```
### slopbouncer report for **Update utils.py**

Score: **35/100**

This pull request was labelled `needs-human-review` so a maintainer can take a closer look.

- 🟡 empty-description: The description is empty or very short. Please explain what this changes and why.
- 🟡 no-tests: Code changed but no tests were added or updated.
- 🔴 sensitive-files: First-time contribution that modifies CI workflows: .github/workflows/release.yml.
```

## Why

Since AI coding tools went mainstream, a lot of maintainers get PRs where the
description is three paragraphs of filler, the change doesn't match the
description, and nobody ran the tests. Same with bug reports that have no way
to reproduce them. Each one only takes a few minutes to triage, but it adds up.

slopbouncer does the first pass. It's plain rules, no AI and no API keys,
so it's fast, free and predictable.

## Setup

Add `.github/workflows/slopbouncer.yml`:

```yaml
name: slopbouncer
on:
  pull_request:
    types: [opened, edited, synchronize, reopened]
  issues:
    types: [opened, edited, reopened]

permissions:
  contents: read
  issues: write
  pull-requests: write

jobs:
  bounce:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4   # only needed if you have a config file
      - uses: Yogeshwarans007/slopbouncer@v0
```

That's it.

## Checks

| id | on | what it looks for |
|---|---|---|
| `empty-description` | PRs | description missing or a couple of words |
| `boilerplate` | both | lots of stock phrases ("I hope this helps", "comprehensive", "delve"...) |
| `missing-linked-issue` | PRs | no `Fixes #123` (info only) |
| `no-tests` | PRs | code changed, tests didn't |
| `huge-diff` | PRs | too many files or lines to review sensibly |
| `sensitive-files` | PRs | a first-time contributor editing CI workflows |
| `no-repro` | issues | a bug report with no way to reproduce it |
| `duplicate` | issues | very similar to an open issue |

Every finding has a weight. The score starts at 100 and each finding takes
its weight off. Below `threshold`, the item gets the label.

## Config

Optional. Put it in `.github/slopbouncer.toml`:

```toml
threshold = 60
label = "needs-human-review"
comment = true
skip_label = "slopbouncer:skip"

min_description_length = 30
max_files = 30
max_changed_lines = 800
duplicate_threshold = 0.6
```

Add the `skip_label` label (case-insensitive) to a pull request or issue and
the bot leaves it alone. Only people with triage access can add labels, so the
author of the text can't opt themselves out.

## Check your own PR before opening it

```bash
pip install git+https://github.com/Yogeshwarans007/slopbouncer   # not on PyPI yet
git diff main > my.diff
slopbouncer check --diff my.diff --title "Fix retry loop" --body description.md
```

## Contributing

Yes please. See [CONTRIBUTING.md](CONTRIBUTING.md). Issues labelled
`good first issue` are a good place to start, and every check is a small,
self-contained function, so adding one is a nice first PR.

## License

MIT
