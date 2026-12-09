from ..diff import words
from ..models import Finding, Issue
from . import check

# words() splits on apostrophes ("can't" -> "can", "t"); the apostrophe-free
# spellings are here because people type them that way.
STOPWORDS = set(
    "the and for with that this from have has was were are not but when what "
    "can cant does doesnt dont into your you its there their then than how "
    "why get got use using used".split()
)


@check("no-repro", target="issue", weight=20)
def no_repro(issue: Issue, ctx):
    body = issue.body.lower()
    if "steps to reproduce" in body or "```" in issue.body:
        return None
    return Finding(
        "no-repro",
        "This bug report has no steps to reproduce. A minimal example or the exact "
        "commands you ran will get it fixed much faster.",
    )


def _tokens(issue: Issue) -> set[str]:
    return {w for w in words(f"{issue.title} {issue.body}") if len(w) > 2 and w not in STOPWORDS}


def similarity(a: Issue, b: Issue) -> float:
    ta, tb = _tokens(a), _tokens(b)
    if not ta or not tb:
        return 0.0
    return len(ta & tb) / len(ta | tb)


@check("duplicate", target="issue", weight=10, level="info")
def duplicate(issue: Issue, ctx):
    best, best_score = None, 0.0
    for other in ctx.open_issues:
        s = similarity(issue, other)
        if s > best_score:
            best, best_score = other, s
    if best is not None and best_score >= ctx.config.duplicate_threshold:
        return Finding(
            "duplicate",
            f"This looks similar to #{best.number} ({best.title}). "
            "If it's the same problem, please add details there instead.",
            level="info",
        )
