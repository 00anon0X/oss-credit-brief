from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Iterable


@dataclass(frozen=True)
class Repo:
    name: str
    url: str
    description: str | None
    language: str | None
    stars: int
    fork: bool
    pushed_at: str | None


@dataclass(frozen=True)
class ScoredRepo:
    repo: Repo
    score: int
    reasons: list[str]
    risks: list[str]

    def as_dict(self) -> dict:
        return {
            "name": self.repo.name,
            "url": self.repo.url,
            "description": self.repo.description,
            "language": self.repo.language,
            "stars": self.repo.stars,
            "pushed_at": self.repo.pushed_at,
            "score": self.score,
            "reasons": self.reasons,
            "risks": self.risks,
        }


def parse_time(value: str | None) -> datetime | None:
    if not value:
        return None
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


def score_repo(repo: Repo, now: str | None = None) -> ScoredRepo:
    now_dt = parse_time(now) if now else datetime.now(timezone.utc)
    assert now_dt is not None
    pushed = parse_time(repo.pushed_at)
    score = 0
    reasons: list[str] = []
    risks: list[str] = []

    if not repo.fork:
        score += 3
        reasons.append("original repository")
    else:
        risks.append("fork")

    if repo.description and len(repo.description.strip()) >= 12:
        score += 2
        reasons.append("has description")
    else:
        risks.append("missing description")

    if repo.language:
        score += 1
        reasons.append(f"uses {repo.language}")

    if repo.stars > 0:
        score += min(2, repo.stars)
        reasons.append("has external interest")

    if pushed:
        age_days = (now_dt - pushed).days
        if age_days <= 30:
            score += 3
            reasons.append("recent activity")
        elif age_days <= 180:
            score += 1
            reasons.append("activity this half-year")
        else:
            risks.append("stale")
    else:
        risks.append("unknown activity date")

    return ScoredRepo(repo=repo, score=max(score, 0), reasons=reasons, risks=risks)


def summarize_profile(login: str, repos: Iterable[Repo], now: str | None = None, limit: int = 5) -> dict:
    scored = sorted(
        (score_repo(repo, now=now) for repo in repos),
        key=lambda item: (item.score, item.repo.stars, item.repo.pushed_at or ""),
        reverse=True,
    )
    top = scored[:limit]
    languages = sorted({item.repo.language for item in scored if item.repo.language})
    strong = [item for item in scored if item.score >= 7]

    pitch = (
        f"{login} maintains public developer tooling and automation projects. "
        f"The strongest repositories show recent activity, clear descriptions, and practical OSS utility. "
        f"Codex credits would help accelerate tests, documentation, issue triage, and feature work for these open-source tools."
    )

    return {
        "login": login,
        "repo_count": len(scored),
        "strong_repo_count": len(strong),
        "languages": languages,
        "top_repositories": [item.as_dict() for item in top],
        "application_pitch": pitch,
        "suggested_form_answer": make_form_answer(login, top),
    }


def make_form_answer(login: str, top: list[ScoredRepo]) -> str:
    repo_lines = "\n".join(
        f"- {item.repo.name}: {item.repo.description or 'Public repository'} ({item.repo.url})"
        for item in top
    )
    return (
        "I maintain open-source developer tooling and automation projects on GitHub. "
        "My work focuses on practical CLI utilities, agent workflows, documentation, testing, and automation.\n\n"
        f"Representative repositories for @{login}:\n{repo_lines}\n\n"
        "I would use Codex credits to improve test coverage, review changes, debug issues, write documentation, "
        "and ship useful features faster for public repositories."
    )
