# oss-credit-brief

Generate a concise open-source application brief from a public GitHub profile.

This is meant for developers applying to OSS credit programs who need a clean summary of:

- strongest public repositories
- recent activity
- repository quality signals
- risks to fix before applying
- a draft application answer

It uses only the public GitHub API. No token is required for normal use.

## Install

```bash
pipx install git+https://github.com/00anon0X/oss-credit-brief.git
```

Or run from a clone:

```bash
python -m oss_credit_brief.cli 00anon0X
```

## Usage

```bash
oss-credit-brief 00anon0X
oss-credit-brief 00anon0X --format json --limit 10
```

Example output includes a ranked repository list and a suggested form answer you can edit before submission.

## Scoring model

Repositories score higher when they are:

- original rather than forks
- recently pushed
- clearly described
- written in an identifiable language
- showing some external interest

The score is intentionally simple and transparent. It is not a replacement for human judgment; it is a fast checklist for improving your profile before applying.

## Development

```bash
python -m pytest -q
python -m oss_credit_brief.cli 00anon0X --limit 3
```

## License

MIT
