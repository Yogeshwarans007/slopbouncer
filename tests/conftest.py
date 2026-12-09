import pytest

from slopbouncer.checks import Context
from slopbouncer.config import Config
from slopbouncer.models import ChangedFile, Issue, PullRequest

GOOD_BODY = (
    "Fixes #12\n\nThe retry loop never reset its counter, so after the first failure "
    "every later request gave up immediately. Reset it on success and add a test."
)


@pytest.fixture
def ctx():
    return Context(Config())


@pytest.fixture
def good_pr():
    return PullRequest(
        number=7,
        title="Reset retry counter after a successful request",
        body=GOOD_BODY,
        author="alice",
        author_association="CONTRIBUTOR",
        files=[
            ChangedFile("src/client.py", additions=3, deletions=1, patch="@@ -1 +1 @@\n-a\n+b"),
            ChangedFile("tests/test_client.py", additions=12, patch="@@ -0,0 +1 @@\n+x"),
        ],
    )


@pytest.fixture
def bug_issue():
    return Issue(
        number=3,
        title="Crash when config file is empty",
        body="Steps to reproduce:\n1. touch config.toml\n2. run `tool`\n\nIt crashes.",
        labels=["bug"],
    )
