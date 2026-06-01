from oss_credit_brief.analyzer import Repo, score_repo, summarize_profile


def test_score_repo_rewards_recent_non_fork_repos_with_description_and_language():
    repo = Repo(
        name="useful-tool",
        url="https://github.com/example/useful-tool",
        description="A small but useful developer tool",
        language="Python",
        stars=3,
        fork=False,
        pushed_at="2026-05-31T12:00:00Z",
    )

    scored = score_repo(repo, now="2026-06-01T00:00:00Z")

    assert scored.score >= 8
    assert "recent activity" in scored.reasons
    assert "has description" in scored.reasons
    assert "original repository" in scored.reasons


def test_score_repo_penalizes_forks_and_stale_repos():
    repo = Repo(
        name="old-fork",
        url="https://github.com/example/old-fork",
        description=None,
        language=None,
        stars=0,
        fork=True,
        pushed_at="2021-01-01T00:00:00Z",
    )

    scored = score_repo(repo, now="2026-06-01T00:00:00Z")

    assert scored.score <= 2
    assert "fork" in scored.risks
    assert "stale" in scored.risks


def test_summarize_profile_picks_top_repositories_and_application_angle():
    repos = [
        Repo("alpha", "https://github.com/me/alpha", "automation helper", "Python", 1, False, "2026-05-20T00:00:00Z"),
        Repo("beta", "https://github.com/me/beta", None, "Shell", 0, True, "2020-01-01T00:00:00Z"),
        Repo("gamma", "https://github.com/me/gamma", "cli for reports", "Python", 5, False, "2026-05-30T00:00:00Z"),
    ]

    summary = summarize_profile("me", repos, now="2026-06-01T00:00:00Z")

    assert summary["login"] == "me"
    assert [r["name"] for r in summary["top_repositories"]] == ["gamma", "alpha", "beta"]
    assert "developer tooling" in summary["application_pitch"].lower()
    assert summary["repo_count"] == 3
