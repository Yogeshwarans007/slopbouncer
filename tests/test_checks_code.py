from slopbouncer.checks.code import huge_diff, no_tests, sensitive_files
from slopbouncer.models import ChangedFile


def test_no_tests(good_pr, ctx):
    assert no_tests(good_pr, ctx) is None
    good_pr.files = [ChangedFile("src/client.py", additions=3)]
    assert no_tests(good_pr, ctx).check == "no-tests"


def test_huge_diff(good_pr, ctx):
    assert huge_diff(good_pr, ctx) is None
    good_pr.files = [ChangedFile(f"src/m{i}.py", additions=10) for i in range(40)]
    assert huge_diff(good_pr, ctx).check == "huge-diff"


def test_huge_diff_by_lines(good_pr, ctx):
    good_pr.files = [ChangedFile("src/big.py", additions=900)]
    assert huge_diff(good_pr, ctx) is not None


def test_workflow_change_by_newcomer(good_pr, ctx):
    good_pr.files.append(ChangedFile(".github/workflows/ci.yml", additions=2))
    assert sensitive_files(good_pr, ctx) is None  # CONTRIBUTOR
    good_pr.author_association = "FIRST_TIME_CONTRIBUTOR"
    f = sensitive_files(good_pr, ctx)
    assert f.level == "error"
    assert ".github/workflows/ci.yml" in f.message


def test_huge_diff_message_singular(good_pr, ctx):
    good_pr.files = [ChangedFile("src/big.py", additions=900)]
    assert "1 file and 900 lines" in huge_diff(good_pr, ctx).message
