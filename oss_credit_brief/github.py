from __future__ import annotations

import json
import urllib.error
import urllib.request
from typing import Any

from .analyzer import Repo


def parse_repo(payload: dict[str, Any]) -> Repo:
    return Repo(
        name=payload["name"],
        url=payload["html_url"],
        description=payload.get("description"),
        language=payload.get("language"),
        stars=int(payload.get("stargazers_count") or 0),
        fork=bool(payload.get("fork")),
        pushed_at=payload.get("pushed_at"),
    )


def fetch_public_repos(login: str, per_page: int = 100) -> list[Repo]:
    url = f"https://api.github.com/users/{login}/repos?per_page={per_page}&sort=pushed&type=owner"
    request = urllib.request.Request(
        url,
        headers={
            "Accept": "application/vnd.github+json",
            "User-Agent": "oss-credit-brief",
        },
    )
    try:
        with urllib.request.urlopen(request, timeout=20) as response:
            data = json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")[:500]
        raise RuntimeError(f"GitHub API error {exc.code}: {detail}") from exc

    if not isinstance(data, list):
        raise RuntimeError(f"Unexpected GitHub API response: {data!r}")
    return [parse_repo(item) for item in data]
