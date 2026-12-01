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
- B2 retired the first generation on the trunk. `rt-data-validation.py`, `validateTestRun.py`,
  `run-validation.sh` and the tracked `validateTestRun.pyc` live only on `master`, the released first
  generation, and are not carried over; bytecode is not source, so none of it lands on the trunk.
- `serial_junit_wrapper.py` does not stay. The surviving tool reads a log pair whose TEST lines carry
  `<testcase>` fragments and writes the CSV and the PNG, so there is no pyserial capture path; it is
  not carried over, and its dependency stays out of the pins (C1).
- The XML expectation format and the six `test_data/*.xml` fixtures are not carried over either. The
  trunk's fixtures are the two log pairs in `tests/data/`: `sut_sample.log` with
  `test_driver_sample.log`, and `SUT-cycle-sample.log` with `TEST-cycle-sample.log`.
- `references.md` and `.gitignore` no longer name `test_data`: the examples point at those fixtures,
  and the ignore list covers the generated CSV, PNG, bytecode and `logs`, not a directory the tree
  does not have.
- B3 gave the trunk its `Dockerfile`: `python:3.11-slim`, the pinned install, a non-root `cfa` user and
  an entry point that runs the sample pair. The image build is not verified here: the Docker socket
  denies access, so no build or run was made, and the container check stays open.
- `validate_all.sh` no longer loops with GNU-only `grep -oP` and no longer claims a `.failures.txt` that
  nothing writes: it forwards a directory (its first argument, `logs` by default) to the tool's own
  `--dir` pairing. Verified here: a directory whose pair is `TEST-<timestamp>.log` with
  `SUT-<timestamp>.log` prints that pair's report and exits 0; with no pairs the tool prints its own
  message and exits 1.
- Neither tracked pair yields drift records (the SUT lines carry buzzer events, the TEST lines none), so
  the sample run prints the PASS report without writing `drift_results.csv` or `drift_analysis.png`;
  the container acceptance needs an environment with Docker and a pair that yields drift records.
- `walkthrough.md` describes neither entry point, so nothing in it contradicts them.
