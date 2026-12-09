from ..diff import is_test_file
from ..models import Finding, PullRequest
from . import check


def is_newcomer(association: str) -> bool:
    return association == "FIRST_TIME_CONTRIBUTOR"


@check("no-tests", weight=15)
def no_tests(pr: PullRequest, ctx):
    code = [f for f in pr.files if not is_test_file(f.path)]
    tests = [f for f in pr.files if is_test_file(f.path)]
    if code and not tests:
        return Finding("no-tests", "Code changed but no tests were added or updated.")


@check("huge-diff", weight=20)
def huge_diff(pr: PullRequest, ctx):
    cfg = ctx.config
    if len(pr.files) > cfg.max_files or pr.changed_lines > cfg.max_changed_lines:
        return Finding(
            "huge-diff",
            f"This touches {len(pr.files)} file{'s' if len(pr.files) != 1 else ''} "
            f"and {pr.changed_lines} lines. "
            "Large PRs are hard to review; consider splitting it up.",
        )


@check("sensitive-files", weight=30, level="error")
def sensitive_files(pr: PullRequest, ctx):
    if not is_newcomer(pr.author_association):
        return None
    touched = [f.path for f in pr.files if f.path.startswith(".github/workflows/")]
    if touched:
        return Finding(
            "sensitive-files",
            "First-time contribution that modifies CI workflows: "
            + ", ".join(touched)
            + ". A maintainer needs to review this carefully before running it.",
            level="error",
            weight=30,
        )
