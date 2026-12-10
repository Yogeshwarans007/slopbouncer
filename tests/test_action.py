from dataclasses import replace

from slopbouncer.action import handle_event
from slopbouncer.config import Config
from slopbouncer.models import PullRequest
from slopbouncer.report import MARKER
from slopbouncer.testing import FakeGitHub


def pr_event(number, action="opened"):
    return {"action": action, "pull_request": {"number": number}}


def test_good_pr_is_left_alone(good_pr):
    gh = FakeGitHub(pulls={7: good_pr})
    result = handle_event("pull_request", pr_event(7), gh, Config())
    assert result.score == 100
    assert gh.call_names() == ["get_pull"]


def test_bad_pr_gets_label_and_comment():
    gh = FakeGitHub(pulls={1: PullRequest(1, "update", "")})
    cfg = Config(threshold=90)
    result = handle_event("pull_request", pr_event(1), gh, cfg)
    assert result.flagged
    assert gh.labels[1] == ["needs-human-review"]
    assert gh.comments[1][0]["body"].startswith(MARKER)


def test_comment_can_be_disabled():
    gh = FakeGitHub(pulls={1: PullRequest(1, "update", "")})
    handle_event("pull_request", pr_event(1), gh, Config(comment=False))
    assert 1 not in gh.comments


def test_issue_event(bug_issue):
    gh = FakeGitHub(issues={3: bug_issue})
    result = handle_event("issues", {"action": "opened", "issue": {"number": 3}}, gh, Config())
    assert result is not None
    assert ("list_open_issues",) in gh.calls


def test_ignored_events(good_pr):
    gh = FakeGitHub(pulls={7: good_pr})
    assert handle_event("pull_request", pr_event(7, "closed"), gh, Config()) is None
    assert handle_event("push", {}, gh, Config()) is None
    assert gh.calls == []


def test_skip_label_on_pull_request_leaves_it_alone(good_pr):
    pr = replace(good_pr, labels=["slopbouncer:skip"])
    gh = FakeGitHub(pulls={7: pr})
    result = handle_event("pull_request", pr_event(7), gh, Config())
    assert result is None
    assert gh.call_names() == ["get_pull"]
    assert gh.labels == {}
    assert gh.comments == {}


def test_skip_label_on_issue_leaves_it_alone(bug_issue):
    issue = replace(bug_issue, labels=["slopbouncer:skip"])
    gh = FakeGitHub(issues={3: issue})
    result = handle_event("issues", {"action": "opened", "issue": {"number": 3}}, gh, Config())
    assert result is None
    # The skip check runs before the open-issues fetch.
    assert gh.call_names() == ["get_issue"]
    assert gh.labels == {}
    assert gh.comments == {}


def test_skip_label_is_case_insensitive(good_pr):
    pr = replace(good_pr, labels=["SlopBouncer:Skip"])
    gh = FakeGitHub(pulls={7: pr})
    assert handle_event("pull_request", pr_event(7), gh, Config()) is None
    assert gh.call_names() == ["get_pull"]


def test_without_skip_label_is_processed(good_pr):
    gh = FakeGitHub(pulls={7: good_pr})
    result = handle_event("pull_request", pr_event(7), gh, Config())
    assert result is not None
    assert result.score == 100


def test_title_marker_is_not_a_skip():
    pr = PullRequest(1, "[skip slopbouncer] update", "body [skip slopbouncer]")
    gh = FakeGitHub(pulls={1: pr})
    result = handle_event("pull_request", pr_event(1), gh, Config(threshold=90))
    assert result is not None
    assert gh.labels[1] == ["needs-human-review"]
