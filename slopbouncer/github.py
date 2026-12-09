"""Tiny GitHub REST client. We only need a handful of endpoints, so no deps."""

import json
import urllib.error
import urllib.parse
import urllib.request

from .models import ChangedFile, Issue, PullRequest

API_URL = "https://api.github.com"


class GitHubError(Exception):
    def __init__(self, message, status=None):
        super().__init__(message)
        self.status = status


def urllib_transport(method, url, headers, body):
    req = urllib.request.Request(url, data=body, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return resp.status, dict(resp.headers), resp.read()
    except urllib.error.HTTPError as e:
        return e.code, dict(e.headers or {}), e.read() or b""


def _login(data: dict) -> str:
    # Deleted accounts come back as "user": null; GitHub shows them as "ghost".
    return (data.get("user") or {}).get("login", "ghost")


def pull_from_api(data: dict, files: list[dict]) -> PullRequest:
    return PullRequest(
        number=data["number"],
        title=data["title"],
        body=data.get("body") or "",  # GitHub sends null for an empty body
        author=_login(data),
        author_association=data.get("author_association", "NONE"),
        draft=data.get("draft", False),
        labels=[lbl["name"] for lbl in data.get("labels", [])],
        files=[
            ChangedFile(
                path=f["filename"],
                status=f.get("status", "modified"),
                additions=f.get("additions", 0),
                deletions=f.get("deletions", 0),
                patch=f.get("patch"),
                previous_path=f.get("previous_filename"),
            )
            for f in files
        ],
    )


def issue_from_api(data: dict) -> Issue:
    return Issue(
        number=data["number"],
        title=data["title"],
        body=data.get("body") or "",
        author=_login(data),
        author_association=data.get("author_association", "NONE"),
        labels=[lbl["name"] for lbl in data.get("labels", [])],
        url=data.get("html_url", ""),
    )


class GitHub:
    def __init__(self, token: str, repo: str, api_url: str = API_URL, transport=None):
        self.token = token
        self.repo = repo
        self.api_url = api_url.rstrip("/")
        self.transport = transport or urllib_transport

    def _call(self, method, path, payload=None):
        url = path if path.startswith("http") else self.api_url + path
        headers = {
            "Accept": "application/vnd.github+json",
            "Authorization": f"Bearer {self.token}",
            "X-GitHub-Api-Version": "2022-11-28",
            "User-Agent": "slopbouncer",
        }
        body = None
        if payload is not None:
            body = json.dumps(payload).encode()
            headers["Content-Type"] = "application/json"
        status, _, data = self.transport(method, url, headers, body)
        if status >= 400:
            raise GitHubError(f"{method} {path} -> {status}: {data[:200]!r}", status)
        return json.loads(data) if data else None

    def get_pull(self, number: int) -> PullRequest:
        data = self._call("GET", f"/repos/{self.repo}/pulls/{number}")
        files = self._call("GET", f"/repos/{self.repo}/pulls/{number}/files")
        return pull_from_api(data, files)

    def get_issue(self, number: int) -> Issue:
        return issue_from_api(self._call("GET", f"/repos/{self.repo}/issues/{number}"))

    def list_open_issues(self) -> list[Issue]:
        data = self._call("GET", f"/repos/{self.repo}/issues?state=open&per_page=100")
        return [issue_from_api(d) for d in data]

    def add_labels(self, number: int, labels: list[str]):
        self._call("POST", f"/repos/{self.repo}/issues/{number}/labels", {"labels": labels})

    def remove_label(self, number: int, label: str):
        name = urllib.parse.quote(label, safe="")
        try:
            self._call("DELETE", f"/repos/{self.repo}/issues/{number}/labels/{name}")
        except GitHubError as e:
            if e.status != 404:  # label wasn't there, fine
                raise

    def list_comments(self, number: int) -> list[dict]:
        return self._call("GET", f"/repos/{self.repo}/issues/{number}/comments")

    def create_comment(self, number: int, body: str):
        return self._call("POST", f"/repos/{self.repo}/issues/{number}/comments", {"body": body})

    def update_comment(self, comment_id: int, body: str):
        return self._call(
            "PATCH", f"/repos/{self.repo}/issues/comments/{comment_id}", {"body": body}
        )
