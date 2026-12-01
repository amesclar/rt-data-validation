## Onboarding state

- `required_checks` in `rules.json` is the exact job name in `.github/workflows/rules.yml`: `rules
  check`. D2 and H1 add their own names to that string as their workflows land, and H2 quotes them
  verbatim.
- `.rules/stack.md` is hand-written: `ai-rules` v0.1.0 ships no `python-cli` profile, so `sync` records
  no profile and `check` warns about it. G1 proposes the profile upstream and I2 deletes this file.
- No target declares an `inventory`, so `.freebuff/rules.md` carries the rules with no workflow
  inventory, skill or hook section. Pointing one at a directory this repository lacks would be a
  defect; there is nothing to point at yet, so the omission is deliberate.
- The check runs as a step in this repository's own job, `.github/workflows/rules.yml` with job name
  `rules check`, rather than calling `amesclar/ai-rules/.github/workflows/rules-check.yml@v0.1.0`. That
  reusable workflow at the tag is the group's copy, but a called workflow reports under its own job
  name (`check / rules check`), and branch protection waits for the single name recorded here.
- A2 proved the check bites: appending a line to `AGENTS.md` on a scratch branch made
  `python scripts/rules.py check` fail, and the edit was reverted.
- tcx-utilities consumes the same `ai-rules` tag, so the profile proposed in G1 has a second consumer.
