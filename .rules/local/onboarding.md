## Onboarding state

- `required_checks` in `rules.json` is provisional. The exact names are whatever A2, D2 and H1 report,
  and H2 requires them verbatim; this line is corrected when those workflows exist.
- `.rules/stack.md` is hand-written: `ai-rules` v0.1.0 ships no `python-cli` profile, so `sync` records
  no profile and `check` warns about it. G1 proposes the profile upstream and I2 deletes this file.
- The `.freebuff` inventory block points only at directories this repository has; the generated target
  carries no skill or hook section.
- tcx-utilities consumes the same `ai-rules` tag, so the profile proposed in G1 has a second consumer.
