import logging

from .checks import Context
from .config import Config
from .engine import Result, evaluate
from .report import render_comment

log = logging.getLogger("slopbouncer")

PR_ACTIONS = {"opened", "edited", "synchronize", "reopened"}
ISSUE_ACTIONS = {"opened", "edited", "reopened"}


def _skip_label_set(item, config: Config) -> bool:
    # Opting out is deliberately label-only. A label can only be added by
    # someone with triage access, while the title and body are written by
    # whoever opened the PR or issue. A "[skip slopbouncer]" marker in that
    # text would let a spammer opt out of the bot, so we don't support one.
    wanted = config.skip_label.casefold()
    return any(label.casefold() == wanted for label in item.labels)


def handle_event(event_name: str, payload: dict, gh, config: Config) -> Result | None:
    action = payload.get("action")
    if event_name == "pull_request":
        if action not in PR_ACTIONS:
            log.info("ignoring pull_request.%s", action)
            return None
        item = gh.get_pull(payload["pull_request"]["number"])
    elif event_name == "issues":
        if action not in ISSUE_ACTIONS:
            log.info("ignoring issues.%s", action)
            return None
        item = gh.get_issue(payload["issue"]["number"])
    else:
        log.info("nothing to do for %s events", event_name)
        return None

    if _skip_label_set(item, config):
        log.info("skipping #%s: %s label is set", item.number, config.skip_label)
        return None

    if event_name == "issues":
        # Only fetch the open-issues list after the skip check.
        ctx = Context(config, open_issues=gh.list_open_issues())
    else:
        ctx = Context(config)

    result = evaluate(item, ctx)
    log.info("#%s scored %s (%d findings)", item.number, result.score, len(result.findings))

    if result.flagged:
        gh.add_labels(item.number, [config.label])
    if config.comment and result.findings:
        gh.create_comment(item.number, render_comment(item, result, config))
    return result
