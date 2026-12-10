from dataclasses import dataclass, field
from functools import cached_property


@dataclass
class ChangedFile:
    path: str
    status: str = "modified"  # added / removed / modified / renamed
    additions: int = 0
    deletions: int = 0
    patch: str | None = None
    previous_path: str | None = None

    @cached_property
    def _parsed_patch(self) -> tuple[list[str], list[str]]:
        from .diff import parse_patch

        return parse_patch(self.patch)

    @property
    def added_lines(self) -> list[str]:
        return self._parsed_patch[0]

    @property
    def removed_lines(self) -> list[str]:
        return self._parsed_patch[1]


@dataclass
class PullRequest:
    number: int
    title: str
    body: str = ""
    author: str = ""
    author_association: str = "NONE"
    draft: bool = False
    labels: list[str] = field(default_factory=list)
    files: list[ChangedFile] = field(default_factory=list)

    @property
    def changed_lines(self) -> int:
        return sum(f.additions + f.deletions for f in self.files)


@dataclass
class Issue:
    number: int
    title: str
    body: str = ""
    author: str = ""
    author_association: str = "NONE"
    labels: list[str] = field(default_factory=list)
    url: str = ""


@dataclass
class Finding:
    check: str
    message: str
    level: str = "warning"  # info / warning / error
    weight: int = 10
