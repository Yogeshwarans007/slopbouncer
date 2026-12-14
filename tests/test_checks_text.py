import pytest

from slopbouncer.checks.text import (
    boilerplate,
    empty_description,
    linked_issues,
    missing_linked_issue,
)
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


@pytest.mark.parametrize(
    ("body", "expected"),
    [
        ("fixes #12", ["12"]),
        ("This closes #4 and resolves #5.", ["4", "5"]),
        ("Fixed: #9", ["9"]),
        ("Fixed:#9", ["9"]),
        ("Fixes octo/widgets#88", ["octo/widgets#88"]),
        ("Fixes https://github.com/octo/widgets/issues/77", ["octo/widgets#77"]),
        ("closes  #2, fixes #2", ["2"]),
        (
            "Fixes octo/widgets#77 and resolves https://github.com/octo/widgets/issues/77",
            ["octo/widgets#77"],
        ),
        (
            "CLOSE #1, Closed: #2, FIX #3, resolved #4",
            ["1", "2", "3", "4"],
        ),
        ("Related to #12", []),
        ("See #4", []),
        ("Prefixes #3 are weird", []),
        ("hot-fix #3", []),
        ("fix the #hashtag parser", []),
        ("Fixes # 12", []),
        ("", []),
    ],
)
def test_linked_issues(body, expected):
    assert linked_issues(body) == expected


@pytest.mark.parametrize(
    "body",
    [
        "closes #12\n\nDescribe the change here.",
        "Resolved: octo/widgets#88\n\nDetails.",
        "Fixes https://github.com/octo/widgets/issues/77",
    ],
)
def test_missing_linked_issue_accepts_closing_keywords(good_pr, ctx, body):
    good_pr.body = body
    assert missing_linked_issue(good_pr, ctx) is None


@pytest.mark.parametrize(
    "body",
    [
        "Related to #12\n\nDetails.",
        "Prefixes #3 are weird",
        "Fixes # 12",
    ],
)
def test_missing_linked_issue_flags_non_closing_references(good_pr, ctx, body):
    good_pr.body = body
    assert missing_linked_issue(good_pr, ctx).check == "missing-linked-issue"
