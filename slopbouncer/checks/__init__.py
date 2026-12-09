"""Check registry.

A check is a function that takes the PR or issue plus a Context and returns
a Finding, a list of findings, or None. Register it with @check and import
the module at the bottom of this file.
"""

from collections.abc import Callable
from dataclasses import dataclass, field

from ..config import Config
from ..models import Issue


@dataclass
class Context:
    config: Config
    open_issues: list[Issue] = field(default_factory=list)


@dataclass
class Check:
    id: str
    func: Callable
    target: str  # "pr", "issue" or "both"
    weight: int
    level: str


REGISTRY: dict[str, Check] = {}


def check(id: str, target: str = "pr", weight: int = 10, level: str = "warning"):
    def decorator(func):
        if id in REGISTRY:
            raise ValueError(f"duplicate check id: {id}")
        REGISTRY[id] = Check(id, func, target, weight, level)
        return func

    return decorator


from . import code, issues, text  # noqa: E402,F401
