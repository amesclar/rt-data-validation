# Jira writes in this repository

- **Every write goes through the agent's own account.** Issue, comment, transition, link, attachment,
  estimate and resolution all use `python scripts/jira_agent.py` (`create`, `comment`, `transition`,
  `set`, `link`, `attach`, `myself`), so the history shows what the agent did. Do not write through the
  Jira integration, which acts as the human account.
- **Screenshots and logs** are attached with `attach <KEY> --file <path> [--name <name>]`, so evidence goes
  through the same path as the report.
- **Reads** (search, get issue, permissions) may keep using the integration tools.
- **Credentials:** the token is read from `FREEBUFF_JIRA_KEY`, or from the variable `--key-variable` names,
  and is never written to the repository, a command line, a log or a ticket. A non-interactive shell does
  not read the profile, so run the script through `zsh -ic`.
- **The script is a pinned copy, not code of this repository.** `tools.lock` names the `repo-tools` tag and
  the sha256, and `.github/workflows/tools-pin.yml` refetches the tagged file and fails when the tag or the
  copy drifts. An upgrade is a bump of the tag in `tools.lock` with a refreshed copy, in a pull request of
  its own; never edit `scripts/jira_agent.py` here.
