from slopbouncer.checks import Context
from slopbouncer.checks.issues import duplicate, no_repro, similarity
from slopbouncer.config import Config
from slopbouncer.models import Issue


def test_repro_present(bug_issue, ctx):
    assert no_repro(bug_issue, ctx) is None


def test_code_block_counts_as_repro(bug_issue, ctx):
    bug_issue.body = "It crashes:\n```\ntool --config x\n```"
    assert no_repro(bug_issue, ctx) is None


def test_no_repro(bug_issue, ctx):
    bug_issue.body = "it doesnt work pls fix asap"
    assert no_repro(bug_issue, ctx).check == "no-repro"


def test_similarity():
    a = Issue(1, "Crash when config file is empty", "")
    b = Issue(2, "Empty config file causes crash", "")
    c = Issue(3, "Add dark mode to the dashboard", "")
    assert similarity(a, b) > 0.5
    assert similarity(a, c) == 0.0


def test_duplicate_found(bug_issue):
    other = Issue(
        9, "Crash when the config file is empty", "touch config.toml then run tool, it crashes"
    )
    ctx = Context(Config(duplicate_threshold=0.4), open_issues=[other])
    f = duplicate(bug_issue, ctx)
    assert f is not None and "#9" in f.message


def test_no_duplicate(bug_issue, ctx):
    ctx.open_issues = [Issue(9, "Add dark mode", "please")]
    assert duplicate(bug_issue, ctx) is None
