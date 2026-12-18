from dataclasses import dataclass

from .checks import REGISTRY, Context
from .config import Config
from .models import Finding, PullRequest


@dataclass
class Result:
    score: int
    findings: list[Finding]
    flagged: bool


def run_checks(item, ctx: Context) -> list[Finding]:
    target = "pr" if isinstance(item, PullRequest) else "issue"
    findings = []
    for chk in REGISTRY.values():
        if chk.target not in (target, "both"):
            continue
        out = chk.func(item, ctx)
        if out is None:
            continue
        if isinstance(out, Finding):
            out = [out]
        findings.extend(out)
    return findings


def score(findings: list[Finding], config: Config) -> Result:
    total = max(0, min(100, 100 - sum(f.weight for f in findings)))
    return Result(score=total, findings=findings, flagged=total < config.threshold)


def evaluate(item, ctx: Context) -> Result:
    return score(run_checks(item, ctx), ctx.config)
