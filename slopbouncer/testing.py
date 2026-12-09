"""An in-memory stand-in for the GitHub client, for tests.

Handy if you're writing tests for a new check or for the action itself.
"""

import itertools

from .models import Issue, PullRequest


class FakeGitHub:
    def __init__(self, pulls=None, issues=None, comments=None):
        self.pulls: dict[int, PullRequest] = dict(pulls or {})
        self.issues: dict[int, Issue] = dict(issues or {})
        self.comments: dict[int, list[dict]] = {k: list(v) for k, v in (comments or {}).items()}
        self.labels: dict[int, list[str]] = {}
        self.calls: list[tuple] = []
        self._ids = itertools.count(1000)

    def get_pull(self, number):
        self.calls.append(("get_pull", number))
        return self.pulls[number]

    def get_issue(self, number):
        self.calls.append(("get_issue", number))
        return self.issues[number]

    def list_open_issues(self):
        self.calls.append(("list_open_issues",))
        return list(self.issues.values())

    def add_labels(self, number, labels):
        self.calls.append(("add_labels", number, list(labels)))
        current = self.labels.setdefault(number, [])
        current.extend(lbl for lbl in labels if lbl not in current)

    def remove_label(self, number, label):
        self.calls.append(("remove_label", number, label))
        if label in self.labels.get(number, []):
            self.labels[number].remove(label)

    def list_comments(self, number):
        self.calls.append(("list_comments", number))
        return list(self.comments.get(number, []))

    def create_comment(self, number, body):
        self.calls.append(("create_comment", number, body))
        comment = {"id": next(self._ids), "body": body, "user": {"login": "github-actions[bot]"}}
        self.comments.setdefault(number, []).append(comment)
        return comment

    def update_comment(self, comment_id, body):
        self.calls.append(("update_comment", comment_id, body))
        for comments in self.comments.values():
            for c in comments:
                if c["id"] == comment_id:
                    c["body"] = body
                    return c
        raise KeyError(comment_id)

    def call_names(self):
        return [c[0] for c in self.calls]
