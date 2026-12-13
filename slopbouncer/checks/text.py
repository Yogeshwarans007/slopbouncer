import re

from ..models import Finding, PullRequest
from . import check

# Phrases that show up again and again in machine-written PR descriptions
# and issues. One of them means nothing; a pile of them is a pretty good
# signal nobody read what they're submitting.
BOILERPLATE_PHRASES = [
    "as an ai",
    "i hope this helps",
    "certainly!",
    "this pr aims to",
    "delve",
    "comprehensive",
    "robust",
    "seamless",
    "enhance",
    "leverage",
    "in conclusion",
    "it is important to note",
    "feel free to",
    "streamline",
]


@check("empty-description", weight=20)
def empty_description(pr: PullRequest, ctx):
    if len(pr.body.strip()) < ctx.config.min_description_length:
        return Finding(
            "empty-description",
            "The description is empty or very short. Please explain what this changes and why.",
        )


@check("boilerplate", target="both", weight=15)
def boilerplate(item, ctx):
    text = f"{item.title}\n{item.body}"
    hits = [p for p in BOILERPLATE_PHRASES if p in text]
    if len(hits) >= ctx.config.boilerplate_min_hits:
        quoted = ", ".join(f'"{h}"' for h in hits[:5])
        return Finding(
            "boilerplate",
            f"The text reads like generated boilerplate ({quoted}). "
            "Please describe the change in your own words.",
        )


LINKED_ISSUE_RE = re.compile(
    r"(?<![\w-])"
    r"(?:close[sd]?|fix(?:e[sd])?|resolve[sd]?)"
    r"(?::\s*|\s+)"
    r"(?:"
    r"#(?P<num>\d+)"
    r"|(?P<repo>[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+)#(?P<repo_num>\d+)"
    r"|https?://(?:www\.)?github\.com/(?P<url_repo>[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+)/issues/(?P<url_num>\d+)"
    r")"
    r"(?!\w)",
    re.IGNORECASE,
)


def linked_issues(body: str) -> list[str]:
    """Return GitHub closing issue references in ``body``, in order without duplicates."""
    if not body:
        return []
    refs: list[str] = []
    seen: set[str] = set()
    for match in LINKED_ISSUE_RE.finditer(body):
        if match.group("num"):
            ref = match.group("num")
        elif match.group("repo"):
            ref = f"{match.group('repo')}#{match.group('repo_num')}"
        else:
            ref = f"{match.group('url_repo')}#{match.group('url_num')}"
        if ref not in seen:
            seen.add(ref)
            refs.append(ref)
    return refs


@check("missing-linked-issue", weight=5, level="info")
def missing_linked_issue(pr: PullRequest, ctx):
    if not linked_issues(pr.body):
        return Finding(
            "missing-linked-issue",
            'No linked issue. If this fixes one, add "Fixes #123" to the description.',
            level="info",
            weight=5,
        )
