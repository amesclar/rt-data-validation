# Contributing

## Licence

This repository is released under the MIT licence (see [LICENSE](LICENSE)). MIT
was chosen deliberately: the tool is a small, dependency-light utility meant to be
copied into other test benches, and a permissive licence with no warranty keeps
that simple. The copyright holder is named in the licence file.

## Branches, commits and pull requests

- **A ticket first.** Every change has a Jira ticket in the `SCRUM` project.
- **Branch from `develop`:** `feature/SCRUM-123-<description>` or
  `fix/SCRUM-123-<description>`. Never commit to `develop` or `master` directly.
- **Commit message:** `SCRUM-123: <summary>` — the key, a colon, then what changed.
- **Pull request title:** `[SCRUM-123] <summary>`.
- **One pull request per change, into `develop`.** `master` is the release branch
  and is advanced only from `develop`.
- Merge only when the required checks are green, then delete the branch.

The generated [AGENTS.md](AGENTS.md) carries the same conventions, worded for
agent tools; this page and that file must not contradict each other.

## Required checks

Two checks are required, by the names the workflows report:

- **`rules check`**, the job in [`.github/workflows/rules.yml`](.github/workflows/rules.yml).
  It runs, in order: `python scripts/rules.py check`, the compiled-pin drift test,
  `pip-audit -r requirements-dev.txt`, `ruff check .`, `ruff format --check .`
  and the full `pytest --cov` suite above the floor in `.coveragerc` (96, the
  measured baseline rounded down; `rules.json` carries the same number and a test
  fails when the two drift apart).
- **`CodeQL Python`**, the job in [`.github/workflows/codeql.yml`](.github/workflows/codeql.yml),
  which scans the Python sources on every pull request and on `master`.

`rules.json` records the same names in `required_checks`.

## Pre-convention history

Commits before this convention use a lowercase `scrum-72` key and were pushed
without pull requests. That history is pre-convention, not drift; do not rewrite it.
