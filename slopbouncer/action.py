import logging

from .checks import Context
from .config import Config
from .engine import Result, evaluate
from .report import render_comment

log = logging.getLogger("slopbouncer")

PR_ACTIONS = {"opened", "edited", "synchronize", "reopened"}
ISSUE_ACTIONS = {"opened", "edited", "reopened"}


def handle_event(event_name: str, payload: dict, gh, config: Config) -> Result | None:
    action = payload.get("action")
    if event_name == "pull_request":
        if action not in PR_ACTIONS:
            log.info("ignoring pull_request.%s", action)
            return None
        item = gh.get_pull(payload["pull_request"]["number"])
        ctx = Context(config)
    elif event_name == "issues":
        if action not in ISSUE_ACTIONS:
            log.info("ignoring issues.%s", action)
            return None
        item = gh.get_issue(payload["issue"]["number"])
        ctx = Context(config, open_issues=gh.list_open_issues())
    else:
        log.info("nothing to do for %s events", event_name)
        return None

    result = evaluate(item, ctx)
    log.info("#%s scored %s (%d findings)", item.number, result.score, len(result.findings))

    if result.flagged:
        gh.add_labels(item.number, [config.label])
    if config.comment and result.findings:
        gh.create_comment(item.number, render_comment(item, result, config))
    return result
