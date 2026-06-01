from oss_credit_brief.github import parse_repo


def test_parse_repo_maps_github_api_payload_to_repo():
    payload = {
        "name": "oss-credit-brief",
        "html_url": "https://github.com/me/oss-credit-brief",
        "description": "Generate OSS application briefs from GitHub profiles",
        "language": "Python",
        "stargazers_count": 2,
        "fork": False,
        "pushed_at": "2026-06-01T00:00:00Z",
    }

    repo = parse_repo(payload)

    assert repo.name == "oss-credit-brief"
    assert repo.url == "https://github.com/me/oss-credit-brief"
    assert repo.description.startswith("Generate OSS")
    assert repo.language == "Python"
    assert repo.stars == 2
    assert repo.fork is False
