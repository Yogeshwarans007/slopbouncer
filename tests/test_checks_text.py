from slopbouncer.checks.text import boilerplate, empty_description, missing_linked_issue
from slopbouncer.models import Issue


def test_good_pr_passes(good_pr, ctx):
    assert empty_description(good_pr, ctx) is None
    assert boilerplate(good_pr, ctx) is None
    assert missing_linked_issue(good_pr, ctx) is None


def test_empty_description(good_pr, ctx):
    good_pr.body = "  fix  "
    assert empty_description(good_pr, ctx).check == "empty-description"


def test_boilerplate(good_pr, ctx):
    good_pr.body = (
        "certainly! this pr aims to deliver a comprehensive and robust fix. i hope this helps!"
    )
    f = boilerplate(good_pr, ctx)
    assert f is not None
    assert "comprehensive" in f.message


def test_boilerplate_on_issues(ctx):
    issue = Issue(
        1, "bug", "as an ai i cannot run this, but it is important to note that delve fails"
    )
    assert boilerplate(issue, ctx) is not None


def test_missing_linked_issue(good_pr, ctx):
    good_pr.body = "Small cleanup of the retry loop, nothing user facing."
    f = missing_linked_issue(good_pr, ctx)
    assert f.level == "info"
