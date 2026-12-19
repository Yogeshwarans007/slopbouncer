from slopbouncer.checks import REGISTRY
from slopbouncer.config import Config
from slopbouncer.engine import evaluate, run_checks, score
from slopbouncer.models import Finding, PullRequest


def test_registry_has_core_checks():
    for cid in [
        "empty-description",
        "boilerplate",
        "no-tests",
        "huge-diff",
        "no-repro",
        "duplicate",
    ]:
        assert cid in REGISTRY


def test_good_pr_scores_100(good_pr, ctx):
    result = evaluate(good_pr, ctx)
    assert result.findings == []
    assert result.score == 100
    assert not result.flagged


def test_targets_are_respected(bug_issue, ctx):
    checks = {f.check for f in run_checks(bug_issue, ctx)}
    assert "no-tests" not in checks


def test_bad_pr_is_flagged(ctx):
    pr = PullRequest(1, "update", "")
    pr.files = []
    result = evaluate(pr, ctx)
    assert "empty-description" in {f.check for f in result.findings}


def test_score_and_threshold():
    findings = [Finding("a", "x", weight=25), Finding("b", "y", weight=20)]
    r = score(findings, Config(threshold=60))
    assert r.score == 55
    assert r.flagged
    assert not score(findings[:1], Config(threshold=60)).flagged


def test_score_is_clamped_to_0_100():
    heavy = [Finding("a", "x", weight=80), Finding("b", "y", weight=55)]
    r = score(heavy, Config(threshold=60))
    assert r.score == 0
    assert r.flagged
    bonus = [Finding("a", "x", weight=-20)]
    assert score(bonus, Config(threshold=60)).score == 100
