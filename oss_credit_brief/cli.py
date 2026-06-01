from __future__ import annotations

import argparse
import json
import sys

from .analyzer import summarize_profile
from .github import fetch_public_repos


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="oss-credit-brief",
        description="Generate an OSS application brief from a public GitHub profile.",
    )
    parser.add_argument("login", help="GitHub username or organization")
    parser.add_argument("--limit", type=int, default=5, help="Number of top repositories to include")
    parser.add_argument("--format", choices=["json", "markdown"], default="markdown")
    return parser


def render_markdown(summary: dict) -> str:
    lines = [
        f"# OSS credit brief for @{summary['login']}",
        "",
        f"Public repositories scanned: {summary['repo_count']}",
        f"Strong candidate repositories: {summary['strong_repo_count']}",
        f"Languages: {', '.join(summary['languages']) if summary['languages'] else 'n/a'}",
        "",
        "## Top repositories",
        "",
    ]
    for repo in summary["top_repositories"]:
        lines.extend(
            [
                f"### {repo['name']} — score {repo['score']}",
                f"URL: {repo['url']}",
                f"Description: {repo['description'] or 'n/a'}",
                f"Language: {repo['language'] or 'n/a'} | Stars: {repo['stars']} | Last pushed: {repo['pushed_at'] or 'n/a'}",
                f"Strengths: {', '.join(repo['reasons']) if repo['reasons'] else 'n/a'}",
                f"Risks: {', '.join(repo['risks']) if repo['risks'] else 'none'}",
                "",
            ]
        )
    lines.extend(
        [
            "## Application pitch",
            "",
            summary["application_pitch"],
            "",
            "## Suggested form answer",
            "",
            summary["suggested_form_answer"],
        ]
    )
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    repos = fetch_public_repos(args.login)
    summary = summarize_profile(args.login, repos, limit=args.limit)
    if args.format == "json":
        print(json.dumps(summary, indent=2))
    else:
        print(render_markdown(summary))
    return 0


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
