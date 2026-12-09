from .config import Config
from .engine import Result
from .models import PullRequest

MARKER = "<!-- slopbouncer -->"

ICONS = {"error": "🔴", "warning": "🟡", "info": "🔵"}


def render_comment(item, result: Result, config: Config) -> str:
    kind = "pull request" if isinstance(item, PullRequest) else "issue"
    lines = [
        MARKER,
        f"### slopbouncer report for **{item.title}**",
        "",
        f"Score: **{result.score}/100**",
        "",
    ]
    if result.flagged:
        lines += [
            f"This {kind} was labelled `{config.label}` so a maintainer can take a closer look.",
            "",
        ]
    for f in result.findings:
        lines.append(f"- {ICONS.get(f.level, '')} **{f.check}**: {f.message}")
    lines += [
        "",
        "<sub>I'm a bot and I can be wrong. If this looks off, just reply and a human will check.</sub>",
    ]
    return "\n".join(lines) + "\n"


def render_text(item, result: Result) -> str:
    lines = [f"score: {result.score}/100" + ("  (would be flagged)" if result.flagged else "")]
    if not result.findings:
        lines.append("no problems found")
    for f in result.findings:
        lines.append(f"[{f.level}] {f.check}: {f.message}")
    return "\n".join(lines) + "\n"
