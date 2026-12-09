from slopbouncer.config import Config
from slopbouncer.engine import Result
from slopbouncer.models import Finding, Issue
from slopbouncer.report import MARKER, render_comment, render_text


def make_result(flagged=True):
    return Result(
        40,
        [Finding("no-tests", "Code changed but no tests."), Finding("x", "info", level="info")],
        flagged,
    )


def test_comment(good_pr):
    md = render_comment(good_pr, make_result(), Config())
    assert md.startswith(MARKER)
    assert "Score: **40/100**" in md
    assert "`needs-human-review`" in md
    assert "**no-tests**" in md
    assert "pull request" in md


def test_comment_for_issue_not_flagged():
    md = render_comment(Issue(1, "t"), make_result(flagged=False), Config())
    assert "labelled" not in md


def test_text(good_pr):
    out = render_text(good_pr, make_result())
    assert out.startswith("score: 40/100  (would be flagged)")
    assert "[warning] no-tests" in out
    assert "no problems found" in render_text(good_pr, Result(100, [], False))
