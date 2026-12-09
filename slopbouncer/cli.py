import argparse
import json
import logging
import os
import sys
from pathlib import Path

from .checks import Context
from .config import DEFAULT_PATH, load_config
from .diff import split_diff
from .engine import evaluate
from .models import PullRequest
from .report import render_text


def build_parser():
    parser = argparse.ArgumentParser(
        prog="slopbouncer",
        description="Catch low-effort pull requests and issues before a maintainer has to.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    a = sub.add_parser("action", help="run inside GitHub Actions")
    a.add_argument("--config", default=DEFAULT_PATH)

    c = sub.add_parser("check", help="check a local diff before you open a PR")
    c.add_argument("--diff", required=True, help="file containing `git diff` output")
    c.add_argument("--title", default="")
    c.add_argument("--body", help="file containing the PR description")
    c.add_argument("--config", default=DEFAULT_PATH)
    return parser


def cmd_check(args) -> int:
    diff = Path(args.diff).read_text(encoding="utf-8")
    body = Path(args.body).read_text(encoding="utf-8") if args.body else ""
    pr = PullRequest(
        number=0,
        title=args.title,
        body=body,
        author_association="FIRST_TIME_CONTRIBUTOR",  # be as strict as we'd be on GitHub
        files=split_diff(diff),
    )
    config = load_config(args.config)
    result = evaluate(pr, Context(config))
    sys.stdout.write(render_text(pr, result))
    return 0


def cmd_action(args) -> int:
    from .action import handle_event
    from .github import GitHub

    logging.basicConfig(level=logging.INFO, format="%(message)s")
    try:
        event_name = os.environ["GITHUB_EVENT_NAME"]
        event_path = os.environ["GITHUB_EVENT_PATH"]
        repo = os.environ["GITHUB_REPOSITORY"]
        token = os.environ["GITHUB_TOKEN"]
    except KeyError as e:
        print(f"slopbouncer: missing environment variable {e}", file=sys.stderr)
        return 2
    with open(event_path, encoding="utf-8") as f:
        payload = json.load(f)
    gh = GitHub(token, repo, api_url=os.environ.get("GITHUB_API_URL", "https://api.github.com"))
    handle_event(event_name, payload, gh, load_config(args.config))
    return 0


def main(argv=None) -> int:
    args = build_parser().parse_args(argv)
    if args.command == "check":
        return cmd_check(args)
    return cmd_action(args)


if __name__ == "__main__":
    raise SystemExit(main())
