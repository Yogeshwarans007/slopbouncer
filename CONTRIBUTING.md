# Contributing

Thanks for wanting to help!

## Getting set up

```bash
git clone https://github.com/<you>/slopbouncer
cd slopbouncer
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
pytest
```

Python 3.11+.

## Picking something to work on

Look for `good first issue`. Comment on the issue before you start so two
people don't do the same thing. If you want to do something bigger that
doesn't have an issue yet, open one first and let's talk about it.

## Pull requests

- One issue per PR.
- Add a test that fails without your change.
- `ruff check .` and `ruff format .` before pushing.
- Write the description yourself and say what you changed and why. Yes, the
  bot will check. :)

## Writing a new check

Checks live in `slopbouncer/checks/`. A check is just a function:

```python
from ..models import Finding
from . import check


@check("my-check", target="pr", weight=10)
def my_check(pr, ctx):
    if something_wrong(pr):
        return Finding("my-check", "Explain what's wrong and how to fix it.")
```

Return `None` if everything is fine. `slopbouncer.testing.FakeGitHub` is
there if you need to test the whole action.

Keep messages friendly. The person reading them might be opening their
first ever PR.
