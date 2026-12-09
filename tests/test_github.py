import json

import pytest

from slopbouncer.github import GitHub, GitHubError


class Transport:
    def __init__(self, routes):
        self.routes = routes
        self.requests = []

    def __call__(self, method, url, headers, body):
        self.requests.append((method, url, headers, json.loads(body) if body else None))
        status, data = self.routes[(method, url)]
        return status, {}, json.dumps(data).encode() if data is not None else b""


API = "https://api.github.com/repos/o/r"
PR = {
    "number": 5,
    "title": "Fix",
    "body": None,
    "user": {"login": "bob"},
    "author_association": "NONE",
    "draft": False,
    "labels": [{"name": "bug"}],
}
FILES = [{"filename": "a.py", "status": "modified", "additions": 1, "deletions": 0, "patch": "+x"}]


def test_get_pull():
    t = Transport(
        {("GET", f"{API}/pulls/5"): (200, PR), ("GET", f"{API}/pulls/5/files"): (200, FILES)}
    )
    pr = GitHub("tok", "o/r", transport=t).get_pull(5)
    assert pr.body == ""
    assert pr.author == "bob"
    assert pr.labels == ["bug"]
    assert pr.files[0].path == "a.py"
    assert t.requests[0][2]["Authorization"] == "Bearer tok"


def test_write_calls():
    t = Transport(
        {
            ("POST", f"{API}/issues/5/labels"): (200, []),
            ("POST", f"{API}/issues/5/comments"): (201, {"id": 1}),
            ("PATCH", f"{API}/issues/comments/1"): (200, {"id": 1}),
            ("DELETE", f"{API}/issues/5/labels/needs%20review"): (404, {"message": "nope"}),
        }
    )
    gh = GitHub("tok", "o/r", transport=t)
    gh.add_labels(5, ["x"])
    gh.create_comment(5, "hello")
    gh.update_comment(1, "edited")
    gh.remove_label(5, "needs review")  # 404 is swallowed
    assert t.requests[0][3] == {"labels": ["x"]}
    assert t.requests[2][3] == {"body": "edited"}


def test_errors_raise():
    t = Transport({("GET", f"{API}/issues/1"): (500, {"message": "boom"})})
    with pytest.raises(GitHubError) as e:
        GitHub("tok", "o/r", transport=t).get_issue(1)
    assert e.value.status == 500


def test_deleted_author_is_ghost():
    issue = {"number": 2, "title": "t", "body": "", "user": None, "labels": []}
    t = Transport({("GET", f"{API}/issues/2"): (200, issue)})
    assert GitHub("tok", "o/r", transport=t).get_issue(2).author == "ghost"
