<!-- GENERATED FILE. Do not edit by hand. -->
<!-- Source of truth: the .rules/ layers (core at https://github.com/amesclar/ai-rules v0.2.4, stack python-cli, then group and local).
     Change a rule there, then run: python scripts/rules.py render -->

# Project rules for AI coding tools

You must follow every rule below for every task, without waiting to be asked. Every agent tool this
repository supports reads the same generated body.

---
<!-- from .rules/core/01-git.md -->

<!-- rule: git -->
# Git, tickets and branches

Stack-blind: these hold whatever the language, the framework or the tracker. A repository fills the
placeholders from `rules.json`; it does not rewrite them.

- **A ticket first.** Every change — code, documentation, configuration and these rule files — has a
  ticket in Jira. If it has none, create one with a story point estimate before you create the branch.
- **"Create ticket to …" means plan, not do.** Create it with a thorough plan — scope, steps, decisions
  needed, tests, acceptance criteria and an estimate — and put the same plan in your reply. Creating the
  ticket, its links and its child tickets is allowed; questions about unclear scope go in the reply.
- **Then wait for direction.** Do not implement, branch or change files for that ticket until the user
  explicitly says to proceed (for example "implement SCRUM-123" or "go ahead").
- **Name the owning repository in the tracker's system field.** A ticket carries the repository its change
  lands in, in the field the tracker keeps for it (`System` in Jira), and the value is one the field
  already offers. Read the field's options before the write: if the owning repository has no option,
  stop, say which option is missing and which repository needs it, and leave the field unset. Do not
  invent the option, create it, substitute a near match or fall back to a retired one; a person adds the
  option in the tracker's field configuration first, and the value is set once it exists.
- **The value comes from the ticket, not from the checkout.** The repository is the one that owns the code
  the ticket changes; the repository the working copy happens to be is not evidence of it.
- **The ticket appears in the branch, the commit and the pull request.** The project key is
  `SCRUM`.
- **Branch naming:** `feature/SCRUM-123-<description>` or `fix/SCRUM-123-<description>`,
  created from an up-to-date `develop`.
- **Commit messages:** `SCRUM-123: <summary>` — the key, a colon, then what changed.
- **Pull request titles:** `[SCRUM-123] <summary>`.
- **Every change goes on a branch** and is merged through a pull request. Never commit directly to
  `develop` or `master`, not even for a one-line or rules-only change. If you notice uncommitted
  work on either branch, create the branch first and commit there.
- **Nothing is complete until the required checks pass.** Merge only when every check branch protection
  requires is green: rules check, CodeQL Python. Do not use an administrator bypass; if a bypass seems necessary,
  ask.
- **Mark the ticket done when the checks pass,** before the merge. Skip a ticket that is already done,
  and do not mark one done when the pull request only partly delivers it — comment why instead. If a check
  fails afterwards or the pull request is closed unmerged, move the ticket back and say why.
- **Record the merge hash.** Right after the merge, comment on the ticket:
  `Merged PR #<n> into <target> as <short-hash>`, where the hash is the merge commit on the target branch,
  not the branch commit.
- **Delete the branch after its merge,** locally and on the remote, as part of completing the merge. Do
  not wait to be asked. Verify first that it is fully merged (`git merge-base --is-ancestor`, then
  `git branch -d`, never `-D`); if the check fails, report it and ask instead of forcing.
- **Stacked pull requests:** retarget the dependent pull request to `develop` before deleting the branch
  it was based on, or the merge closes it.
- **Never delete** `develop` or `master`.
- **Estimate every ticket** with Fibonacci story points (1, 2, 3, 5, 8, 13) when you create it, and
  estimate a ticket you pick up that has none. Line count is an anchor, not the definition: weigh
  complexity, uncertainty and work that is not code. Split anything above 8 points.
- **Give the estimate a rationale:** one line at the end of the description,
  `Estimate: <n> points. <why>.`
- **Create an epic when a ticket is split** into two or more tickets and no existing epic covers the
  work: unpointed, titled for the outcome, listing every child with its estimate, the scope boundary and
  what is out of scope. Set the parent on every resulting ticket, the spike included; a `Relates` link
  between the pieces does not replace it. A fitting epic wins — use it rather than making another, but do
  not force pieces into an unrelated epic to avoid creating one.
- **Dependencies are links, not prose.** When one ticket cannot start or finish before another, link them:
  `Blocks` when one must be done first (the blocker points at the blocked ticket, which then "is blocked
  by" it), `Relates` for loose or parallel connections. Hierarchy is the parent field, not a link.
- **Check the blockers first.** When you pick up a ticket, read its "is blocked by" links; if a blocker
  is not done, say so before starting and ask how to proceed.
- **Say what you unblocked.** When you finish a ticket, name the tickets it blocked in your summary.

---
<!-- from .rules/core/02-tests.md -->

<!-- rule: tests -->
# Tests and gates

The policy here is stack-blind. Which command runs is the stack profile's business: this file says
"your gates", the profile says which command they are, and a stack is named in one place only.

- **Tests ship with the change.** Create or update unit tests for every functional code change without
  waiting to be asked.
- **A task is complete only when the declared gates run and exit 0.** No gates, no completion: a
  repository whose gate commands are unknown is not finished, whatever the code looks like.
- **Run the same checks CI runs before you push.** The commands come from the stack profile
  (`.rules/stack.md`), not from memory.
- **Branch protection is the enforcement.** `develop` and `master` require the checks to pass;
  do not push through them and do not use an administrator bypass without asking.
- **Fix findings; do not hide them.** Never make a check pass by disabling it, lowering a coverage
  threshold or adding a blanket suppression. A suppression needs a one-line reason next to it, in the
  code or the config.
- **Coverage thresholds ratchet up.** Each coverage gate a profile declares in its `coverage-gates`
  line sits at that gate's measured baseline rounded down, so it fails on a drop instead of tolerating
  one. The threshold is that gate's own parameter in `rules.json` — `backend_coverage` for a declared
  backend gate, `frontend_coverage` for a declared frontend gate — and a copy sets only the gates it
  has: no frontend gate, no `frontend_coverage`, and no sentence here claiming one. Raise a threshold
  with the release in which the baseline rises above it; lower one only with a linked ticket that
  states why, and record the new numbers in that release's notes.
- **One source, generated files.** A value that appears in more than one file is generated from one
  source, and a test fails when a generated file drifts. Do not edit a generated file by hand; change the
  source and regenerate.
- **A how-to is a skill, a what is a rule.** A reusable workflow (a skill, a runbook) explains how to do
  something and stays tool-neutral; a rule says it must be done. Keep the two consistent, and never put
  the same command in both places with different flags.
- **A profile that names no gates cannot satisfy this rule,** and there is no profile that can excuse it.

---
<!-- from .rules/core/03-docs.md -->

<!-- rule: docs -->
# Documentation

- **Documentation moves with the code.** Update the documentation in the same change, before or alongside
  the code, never afterwards.
- **The requirements record is live.** A capability that arrives, changes or leaves gets its requirement
  written down in the project's requirements file, naming the ticket that did it. The section titles are
  fixed by the repository's documentation rule: a new capability joins the matching group rather than
  adding a group.
- **Never complete a change of scope or of a technical dependency without the documentation for it.**
- **The front page stays a front page.** The README says what the project is, shows it, maps its
  architecture and links to the detail; longer material lives in `docs/`, whose index lists every page,
  and every relative link and image path resolves. The repository's documentation rule names the pages
  and the size limit.

---
<!-- from .rules/core/04-review.md -->

<!-- rule: review -->
# Release review

What the periodic deep review is, when it runs and what it must leave behind. It is not a release gate:
CI gates the release, the review produces tickets.

- **Every release is reviewed automatically.** The gates already run the documented tests, the linters,
  the dependency audits and the image scan; the review adds no blocking step to that list.
- **The deep review runs on a cadence:** every minor release, and any patch that touches dependencies,
  authentication or the content security policy. A handful of times a year.
- **Never by version parity.** An even-numbered patch is not structurally different from an odd one, and
  gating on parity would skip exactly the releases that change dependencies.
- **Between releases,** dependency updates and a periodic audit pass cover drift; the deep review is
  about structure, not advisories.
- **Documentation:** the documentation tests are green, the front page is inside its size limit and names
  only files that exist, every documentation page is still true, and nothing points at a file, route or
  setting that has gone.
- **Dependencies:** every audit is clean or every finding has a ticket; the dependency queue has been read
  and anything stale was merged or closed with a reason.
- **Maintainability on five axes.** *Size* — every source file under about 400 lines (list the
  largest); *duplication* — a helper used twice is shared, not copied; *coupling* — a module's imports
  stay inside its layer, and a service does not reach into the web layer; *coverage and tests* — the gates
  are at or above the measured baseline and no test only asserts a mock; *churn* — the files changed most
  often since the last minor are the ones worth splitting next.
- **Security and configuration:** headers on every response, every exception still justified in a
  comment, rate limits on the proxied endpoints, no secret in the repository or in a client bundle, and
  the deployed service still reporting its configured keys.
- **Record the outcome in one line, in the release notes,** and open every ticket it names before the
  release is tagged:

  ```
  Review: YYYY-MM-DD — clean
  Review: YYYY-MM-DD — follow-ups SCRUM-123, SCRUM-124
  ```

  A clean review says so; it never leaves the line out.
- **Read the override list.** Once a quarter, read every override in `rules.json`; an override nobody can
  explain any more is a rule waiting to be written upstream or dropped.

---
<!-- from .rules/core/05-release.md -->

<!-- rule: release -->
# Releases and versions

- **One source for the version.** A `VERSION` file holds plain semver `MAJOR.MINOR.PATCH` with no `v`.
  Nothing else is the version.
- **Keep the manifests in sync with it** using the mechanism the stack profile names. A test fails when
  they disagree, and the version is never hardcoded in code or markup: the build reads the file.
- **Release notes for every release,** one file per version, covering features, fixes, performance and
  rules, committed with the version bump. A release whose notes are missing is not a release.
- **Tag from the release branch,** `v` plus the contents of `VERSION`, with the notes as the tag message.
- **Dependency updates ride the next release.** They merge into `develop` like any other change, and
  `develop` deploys nothing.
- **A security fix may go straight to production:** cherry-pick the bump onto a
  `fix/SCRUM-123-<description>` branch from `master`, open the pull request against
  `master`, and cut a patch release so the image tag and the health endpoint stay traceable.
- **Dependency updates are scheduled, grouped and reviewed:** a weekly bot opens pull requests against
  `develop`, routine minor and patch bumps grouped per ecosystem, a major version on its own. The queue is
  read at review time rather than left to age.
- **Deploys are deliberate.** Nothing deploys `develop` automatically; a release is the only routine way
  production changes. A deploy from anywhere else is asked for by name, and the repository's deployment
  rule says where that is allowed.

---
<!-- from .rules/stack.md (python-cli) -->

<!-- profile: python-cli -->
<!-- coverage-gates: backend -->
# Stack profile: Python command-line tool

Supplies the commands the stack-blind rules leave to "your gates", for a Python command-line tool
with no service and no container image. Two layouts are supported, and a copy is one of them.

- **Packaged**: one distribution declared by `pyproject.toml`, installed as a console script.
- **Single module**: one script at the repository root, run as `python3 <module>.py`, with
  `requirements.in` compiled to `requirements.txt` for the runtime and a dev requirements pair for
  the toolchain. There is no wheel and no console script to install.

## Gates

Both layouts run the same lint and test commands. Run `ruff check .` and then
`ruff format --check .` for lint, security and formatting; run `pytest --cov` for the tests, whose
threshold lives in `.coveragerc`.

The build gate is where they differ.

- Packaged: the wheel builds and installs, so the gate is a build followed by an install into a fresh
  virtual environment and one run of the installed command.
- Single module: there is no artifact to install, so the gate is the module run on a checked-in
  fixture pair, for example `python3 <module>.py --dir tests/data`.

When the tool has dependencies at all, add `pip-audit`: over the installed environment for the
packaged layout, or against the compiled dev pins for the single-module layout. Run every command
CI runs before you push.

The Python suite is this profile's backend gate; its threshold is `backend_coverage` in `rules.json`.

## Packaging

- **Packaged**: `pyproject.toml` is the single source of the package: metadata, the build backend, and
  a `[project.scripts]` entry for every command the tool installs.
- **Packaged**: a console script is declared in `[project.scripts]`, never as a loose file in
  `scripts/`; the module it names has a `main()` that returns an exit code.
- **Packaged**: `setuptools.build_meta` with `[tool.setuptools.packages.find]` keeps the import package
  and the distribution name apart, so a build ships exactly the package the tests import.
- **Single module**: the script stays at the root and takes its inputs as arguments. It needs no
  `pyproject.toml`, and adding one only to satisfy this profile is not a gate.
- **Single module**: `requirements.in` holds the direct runtime pins and `requirements.txt` is their
  compiled lockfile; `requirements-dev.in` and `requirements-dev.txt` do the same for `pytest`, `ruff`,
  `pip-tools` and `pytest-cov`. A hand edit to a compiled file is drift, and a test that recompiles the
  pair is how that stays true.
- Installing the built wheel into a fresh virtual environment and running the command is the packaged
  build gate: a tool with no image is proved by the artifact a user actually installs. The
  single-module gate is the module run on a fixture pair.

## Tests

- `pytest`, tests in `tests/`, mirroring the import package or the module under test.
- The coverage threshold lives in `.coveragerc` as `[report] fail_under`, so `pytest --cov` enforces it
  with no flag anyone can drop from a command line.
- Every console script gets a test that runs `main()` against a fixture input and asserts the exit code
  and the output, not only the library function behind it. A single-module tool gets the same test by
  calling its `main()`.
- Parsers and converters are tested with fixture files checked in beside the test, so a format change is
  a diff and not a hand-built string.

## Dependencies

- Standard library first: a tool that reads, formats or converts a file format carries no dependency for
  what the standard library already does, and one that arrives is justified in the pull request.
- **Packaged**: runtime dependencies are declared in `pyproject.toml` with a lower bound; `pytest`,
  `ruff` and the build tooling go under `[project.optional-dependencies]` or a dev requirements file,
  never into the runtime set.
- **Single module**: runtime dependencies are pinned in `requirements.in` and compiled into
  `requirements.txt`; the toolchain goes in `requirements-dev.in` and `requirements-dev.txt`, and the
  compiled runtime file must not carry a toolchain pin.
- For the packaged layout, installing the project in a clean environment is the check that the declared
  set is complete: a module imported but not declared fails there and nowhere else. For the
  single-module layout, a clean virtual environment with the runtime pins installed and one run on a
  fixture pair is the same check.

---
<!-- from .rules/local/jira.md -->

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

---
<!-- from .rules/local/onboarding.md -->

## Onboarding state

- `required_checks` in `rules.json` is the exact job name in `.github/workflows/rules.yml`: `rules
  check`. D2 keeps its gates inside that job rather than a second `tests.yml` (SCRUM-465): branch
  protection binds to the single name and a second job could not gate a merge until H2 landed, and
  B4 retired the container whose Python 3.11 the ticket wanted to match, so it does not add a
  version matrix either. H1 still adds its own name to that string as its workflow lands, and H2
  quotes them verbatim.
- SCRUM-477 re-pins this copy to `ai-rules` v0.2.2. The `python-cli` profile landed upstream
  (SCRUM-459) and names both layouts: a packaged console script and this tree's single module with
  the compiled `requirements*.txt` pins. `python3 scripts/rules.py sync v0.2.2` vendors the profile,
  replaces the hand-written `.rules/stack.md` with it and rewrites `.rules/upstream.json`, so `check`
  no longer warns about a hand-written profile and `rules.json` records `ref` v0.2.2. The v0.2.2 core
  also reaches the four gates through the same declared backend gate. The profile's packaged layout does
  not apply here, and no frontend gate is claimed: `check` reads only the gates this profile declares.
- SCRUM-531 re-pins this copy to `ai-rules` v0.2.3. Its core and profile text is byte-identical
  to v0.2.2, so the rendered targets change only in the generated header's ref: the vendored
  profile, the four-gate reach and the packaged layout SCRUM-477 recorded are unchanged, and
  `python3 scripts/rules.py sync v0.2.3` rewrites `.rules/upstream.json` with the same file hashes.
  Upstream, v0.2.3 genericizes the README's sample `params` values and adds its "what this
  repository does not hold" section: no tracker URL, credentials, token, deploy key or GitHub secret
  lives in the rules, a copy authenticates to its own tracker and CI with what it already has, and a
  required `rules check` is the enforcement rather than a credential. It also records the third
  onboarding's friction. No rule text moved, so neither an override nor a local rule follows from it.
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
- `validate_all.sh` no longer loops with GNU-only `grep -oP` and no longer claims a `.failures.txt`
  that nothing writes: it forwards a directory (its first argument, `logs` by default) to the tool's own
  `--dir` pairing. Verified here: a directory whose pair is `TEST-<timestamp>.log` with
  `SUT-<timestamp>.log` prints that pair's report and exits 0; with no pairs the tool prints its own
  message and exits 1.

- B4 runs the tool in a venv, and the container stays out (SCRUM-479). `requirements.txt` re-pins
  `numpy==2.5.5` in the same change, because `numpy==2.4.0` is yanked ("Backward compatibility
  bug"). Verified here: a fresh venv installs `requirements.txt` without the yanked-version warning, and `rt_data_validation.py --sut tests/data/sut_sample.log --test tests/data/test_driver_sample.log`
  ran and exited 0. The excerpt is shorter than its cycle, so once the parser reads it again the
  report names the buzzers it does not carry instead of reporting PASS (SCRUM-480); SCRUM-466's
  acceptance records that run instead of a build.

- C1 splits the pins (SCRUM-464). `requirements.in` feeds the runtime `requirements.txt`: matplotlib
  3.10.8 (Agg is selected before pyplot), numpy 2.5.5, pillow 12.0.0, python-dateutil and six, plus
  the matplotlib transitives; pytest, pluggy, iniconfig and Pygments leave it. `requirements-dev.in`
  adds pytest 9.0.2, pytest-cov 7.1.0 and ruff 0.17.6 on top of the runtime pins, and its compiled
  file carries coverage 7.18.0. `tests/test_pins.py` compares every direct pin with its `.in` input, so a
  hand edit fails and a regenerated pair passes; `references.md` documents the pip-compile regeneration.
  CI installs `requirements-dev.txt` and runs the drift test in the `rules check` job.

- SCRUM-481 makes the pins reproducible. Both `.txt` files are now the actual `pip-compile` 7.7.0
  output (`--upgrade --no-header --no-emit-index-url --no-emit-trusted-host --no-strip-extras`), so
  the dev file no longer carries a `-r requirements.txt` line the compiler never writes, and the
  regeneration in `references.md` reproduces the committed files. `pip-tools` joins the toolchain pins,
  and `tests/test_pins.py` recompiles each pair into a temporary file and compares the whole file, so a
  hand edit to a transitive pin fails too. The runtime transitives moved with the regeneration:
  contourpy 1.4.0, fonttools 4.69.1, kiwisolver 1.5.1, packaging 26.4, pyparsing 3.3.3, and in the
  toolchain pluggy 1.7.0, iniconfig 2.3.1, pygments 2.21.0.

- SCRUM-480 restores the gate baseline. `parse_log_line` accepts the prefix the spec writes and
  every fixture carries, `[<timestamp>.`, with or without a fractional part; the old pattern
  demanded three to six digits and a closing bracket that no log line has, so nothing parsed. The
  label-consistency check the spec's Consistency section names is back, so a `BuzzerEvent` or
  `EndEvent` whose `whichtest` disagrees with its `StartEvent` fails alignment and names its line.
  The tests that described the retired capture path follow the tool: they read `drift_records` (not
  `drift_data`), the 30 s buzzer logged at `09:00:31.500` drifts 1500 ms (not 1000 ms), and a
  line-number error reads `[Line 7]` (not `[SUT Line 7]`). `ruff check .`, `ruff format --check .`
  and `pytest` are green, the twenty lint findings and six test failures gone; `ruff format` also
  formatted the hand-vendored `scripts/rules.py`, and `python3 scripts/rules.py check` still
  passes.

- SCRUM-461 moves the tests under `tests/` and makes the coverage floor real. `test_validation.py`
  left the repository root for `tests/test_validation.py`, `pytest.ini` sets `testpaths = tests` and
  `pythonpath = .`, and `.coveragerc` holds the 80 floor the stack profile's `pytest --cov` command
  enforces: the suite stands at 96%, so a commit that drops below 80 fails the run rather than a
  document. The original seven tests keep their assertions; the new cases cover the tolerant
  timestamp prefix (no fraction, 1/3/6 digits, malformed XML), the 250 ms duration tolerance at
  0.25 s and just past it (0.250001 s), a full 1min activation table with zero drift, count mismatch,
  `discover_log_pairs`, `print_stats`, and the CSV column contract (`run,iteration,label,sec,drift_ms`).
  The suite exposed one real defect: `print_stats` called `statistics.stdev` on a single drift record
  and raised `StatisticsError`, so a one-buzzer pair crashed after validation; it now prints `n/a`
  for the deviation when there is one sample.

- SCRUM-463 proves the plotting path headless. `matplotlib.use("Agg")` runs before `pyplot` is
  imported, and `test_generate_plot_is_headless_and_writes_a_real_png` clears `MPLBACKEND`, calls
  `generate_plot` on a hand-built record list in a temporary directory, asserts the selected backend
  is `agg`, and opens the written `drift_analysis.png` with pillow to check it is neither empty nor
  1x1. The matplotlib pin already carries Agg, so no dependency changed.

- SCRUM-465 makes CI run the gates. The `rules check` job now also runs `ruff check .`,
  `ruff format --check .` and the full `pytest --cov` suite, so the green baseline is no longer
  verified locally only. The `tests check` name the ticket proposed is not added: D1 put the suite
  under `tests/`, and the single required check already installs `requirements-dev.txt`.

- SCRUM-469 makes `VERSION` the single source. It holds `0.1.0`, the tool reads it at import
  into `VERSION`, and the report header and every CSV row print that value. No code restates the
  number: releasing edits `VERSION` and nothing else.
  `test_version_file_is_the_single_source` fails when `VERSION` and the module disagree, and the CSV
  test checks the header's `version` column. The CSV contract is now
  `run,version,iteration,label,sec,drift_ms`.

- SCRUM-470 writes the docs set. `docs/index.md` lists every page and
  `docs/product-requirements.md` carries the inputs (both log formats line by line), the outputs,
  the 250 ms tolerance and why, the activation tables, the hardware context the records assume and
  what is out of scope. It states that the log-pair generation is current and the XML/JUnit path is
  retired, and it carries the CSV column contract `run,version,iteration,label,sec,drift_ms`. Its
  tables match `EXPECTED_ACTIVATIONS` and `DURATION_MAP` in the tool. The front-page link waits for
  E2, so no page names a README this tree does not have yet.

- SCRUM-471 states the repository's terms. `LICENSE` is MIT, chosen because the tool is a
  small, dependency-light utility meant to be copied into other test benches; `CONTRIBUTING.md`
  records that reason, the branch/commit/pull-request convention, the required check by its exact
  name (`rules check`) and the pre-convention history (the lowercase `scrum-72` key, no pull
  requests). `.github/CODEOWNERS` requests `@amesclar` on every pull request and on `.rules/core` by
  path. H2 adds the review requirement this page only describes.

- SCRUM-474 adds the watchers. `.github/workflows/codeql.yml` runs `github/codeql-action` v4
  (the Node 24 major; v3 is deprecated in December 2026) against Python on pull requests into
  `develop` and `master`, on pushes and weekly; its check name is `CodeQL Python`, now recorded in
  `rules.json` and `CONTRIBUTING.md`. `.github/dependabot.yml` covers pip (both `requirements*.txt`
  in the root) and github-actions, weekly. Read from the repository API, not enabled again: secret
  scanning `enabled`, secret-scanning push protection `enabled`, Dependabot security updates
  `enabled`; code scanning default setup was `not-configured`, so this workflow is the advanced
  setup. Dependabot's first pull request arrives after the configuration is on the default branch;
  it cannot be forced from here.

- SCRUM-475 protects the trunk. `develop` and `master` require a pull request, one approving review
  (SCRUM-529 drops the count to zero), the exact checks the workflows report (`rules check` and
  `CodeQL Python`), and forbid force pushes and deletions. The repository has one maintainer, so
  `enforce_admins` stays false: the owner's admin role can still merge without a second reviewer,
  while a non-admin push and a failing check are rejected. Read back from the branch-protection API
  after applying it.

- SCRUM-529 drops the second approval. Both protected branches keep the pull-request requirement,
  the two required checks (`rules check` and `CodeQL Python`) and the force-push and deletion blocks,
  but `required_approving_review_count` is 0: a pull request merges with its checks green and no
  approving review, so the single maintainer no longer needs the administrator bypass the one-review
  count forced. `enforce_admins` stays false and a failing check still rejects the merge. `master`
  still carries the one-review wording until the next release advances it from `develop`. Read back
  from the branch-protection API after applying it.

- SCRUM-473 writes the front page. `README.md` says what the tool validates, names both log
  formats, installs from `requirements.txt`, shows `--dir logs` and the sample-pair command with
  `--test`/`--sut`, and lists the CSV and PNG, the 250 ms tolerance, the test command and the links
  to `docs/`, `walkthrough.md`, `CONTRIBUTING.md` and `LICENSE`. It names no Dockerfile and no
  `serial_junit_wrapper.py`, because B2 and B4 removed them, and it warns that the sample excerpt is
  truncated. `docs/index.md` now links the front page.

- SCRUM-478 releases 0.1.0 from the release branch. `docs/releases/0.1.0.md` names the gates
  (`rules check` and `CodeQL Python`), the pins, the CSV and PNG artefacts and the retired first
  generation; `VERSION` holds `0.1.0` and the console header prints it. `master` is advanced from
  `develop` by a pull request first, because it still held the superseded generation and a tag on it
  would have released that instead. The tag is `v0.1.0` on the `master` head.

- SCRUM-508 releases 0.1.1. Nothing in the tool changed: `VERSION` moves to `0.1.1` so a tag
  names the tree that carries the v0.2.2 re-pin, and `docs/releases/0.1.1.md` says what moved
  (`.rules` at v0.2.2, the upstream profile, the per-gate coverage wording) and what did not (the
  parser, the tolerance, the CSV columns, the pins, the gates). `master` advances from `develop` by a
  pull request before the tag, so `v0.1.1` is cut from the branch it belongs to.

- SCRUM-530 releases 0.1.2. Nothing in the tool changed: `VERSION` moves to 0.1.2 so a
  tag names the tree that carries the zero-review protection (SCRUM-529) and the pillow
  13.0.0 and pytest 9.0.3 pins (SCRUM-528), and `docs/releases/0.1.2.md` says what moved
  and what did not (the parser, the tolerance, the CSV columns, the gates). `master`
  advances from `develop` by a pull request before the tag, so `v0.1.2` is cut from the
  branch it belongs to.

- SCRUM-482 moves the workflow off the Node 20 runtime, which GitHub Actions retired on
  2026-09-23. Both actions in `rules check` now run their current majors,
  `actions/checkout@v7` and `actions/setup-python@v7`, which declare Node 24; no input changed,
  because the job checks out the triggering ref once, does not push and never sets
  `persist-credentials`. The node24 majors need a recent runner (checkout v7 asks for v2.329.0,
  setup-python v6's node24 move for v2.327.1), which `ubuntu-latest` on GitHub-hosted runners
  satisfies.

- SCRUM-534 releases 0.1.3. Nothing in the tool changed: `VERSION` moves to 0.1.3 so a
  tag names the tree that carries the v0.2.3 re-pin (SCRUM-531, merged as 472fa96), and
  `docs/releases/0.1.3.md` says what moved and what did not (the parser, the tolerance,
  the CSV columns, the pins, the gates). `master` advances from `develop` by a pull
  request before the tag, so `v0.1.3` is cut from the branch it belongs to.

- SCRUM-537 releases 0.1.4. Nothing in the tool changed: `VERSION` moves to 0.1.4 so a
  tag names the tree that carries the matplotlib 3.11.2 bump (SCRUM-536, merged as 045620e
  from PR #25), and `docs/releases/0.1.4.md` says what moved (the pin, the Python 3.11
  floor, the text and font stack, and why no tolerance moved) and what did not (the parser,
  the tolerance, the CSV columns, the gates). Because the patch touches dependencies, the
  notes also carry the deep review: `pip-audit` is clean, the docs links resolve, and the
  572-line `scripts/rules.py` is the one file over the ~400-line mark (SCRUM-538). `master`
  advances from `develop` by a pull request before the tag, so `v0.1.4` is cut from the
  branch it belongs to.

- SCRUM-538 splits the rules renderer. `scripts/rules.py` keeps the CLI and every message
  (`render`, `check`, `sync`, the usage line, each `FAIL`/`OK` and the `Wrote ... bytes`
  lines), and the phases move to `scripts/ruleslib/`: `config.py` holds the paths,
  `rules.json` and the upstream manifest, the parameters and the stack profile; `layers.py`
  reads the vendored core, the overrides and the skills/hooks inventory; `render.py` holds
  the body, the targets, the drift check and the writer; `sync.py` holds the upstream clone
  and the recorded manifest. No source file is over the ~400-line mark now: `scripts/rules.py`
  is 77 lines and the largest is `rt_data_validation.py` at 399. The output stayed
  byte-identical: the rendered targets and a `sync v0.2.3` run, stdout included, match the
  pre-split tree, and `check` is still the gate.

- SCRUM-542 releases 0.1.5. Nothing in the tool's behaviour changed: `VERSION` moves to
  0.1.5 so a tag names the tree that carries the rules renderer split (SCRUM-538, merged
  as d8338f1 from PR #35), and `docs/releases/0.1.5.md` says what moved (the 572-line
  `scripts/rules.py` becoming a 77-line CLI plus `scripts/ruleslib/`) and what did not
  (the parser, the tolerance, the CSV columns, the pins, the gates). No dependency
  moved, so no deep-review line applies. `master` advances from `develop` by a pull request
  before the tag, so `v0.1.5` is cut from the branch it belongs to.

- SCRUM-545 bumps python-dateutil to 4.0.0 (Dependabot PR #38, merged as 2814339 from
  PR #40). The 4.0 major needs Python 3.11 or newer, drops its `six` dependency, which
  stays a direct runtime pin, and replaces its bundled time-zone database with
  `tzdata==2026.6`, so both compiled files gained that pin. The tool does not import
  dateutil; matplotlib 3.11.2 does, so the suite and the PNG path were re-run with both
  installed, and the drift test still recompiles each pair.

- SCRUM-546 bumps pytest to 9.2.0 (Dependabot PR #39, merged as 0f68676 from PR #41).
  Its removals (`-c` rejecting a missing or unloadable path, and keyword-only
  `parametrize` arguments) do not touch this suite, which passes no `-c` option and no
  positional `indirect`/`ids`/`scope`.

- SCRUM-547 releases 0.1.6. Nothing in the tool changed: `VERSION` moves to 0.1.6 so a
  tag names the tree that carries SCRUM-545 and SCRUM-546, and `docs/releases/0.1.6.md`
  says what moved and what did not. Because the patch touches dependencies, the notes
  carry the deep review: `Review: 2026-12-04 — clean`, with `pip-audit` clean, the
  dependency queue empty, the docs links and sizes checked, every source file under the
  ~400-line mark and coverage at its 96% baseline. `master` advances from `develop` by a
  pull request before the tag, so `v0.1.6` is cut from the branch it belongs to.

- SCRUM-555 drops the `six` pin. Nothing imports it, matplotlib 3.11.2 does not
  require it, and python-dateutil 4.0 no longer depends on it, so it leaves
  `requirements.in` and both compiled files.

- SCRUM-550 puts the audit in the gate and ratchets the floor. `rules check` installs
  `pip-audit` and audits `requirements-dev.txt`, so an advisory blocks a merge like any
  other gate; the coverage floor moves to 96 in `.coveragerc` and `rules.json`, at the
  measured 96.17% baseline, and a test in `tests/test_pins.py` fails when the two disagree.

- SCRUM-553 states and exercises the Python floor. `README.md` and
  `docs/product-requirements.md` say Python 3.11 or newer, the floor python-dateutil
  4.0.0 declares, and `rules check` grows an advisory `python 3.11` job that installs
  the dev pins and runs the suite; branch protection still requires only the two checks.
  A first version of that job ran 3.11 and failed at install: numpy 2.5.5 and contourpy
  1.4.0 need 3.12, so the real floor is 3.12, which CI already runs. The job is gone;
  `tests/test_pins.py` now reads each dev pin's `Requires-Python` and fails when README's
  stated floor is not the newest one the pins declare.

- SCRUM-557 groups Dependabot's bumps. `.github/dependabot.yml` opens one pull request
  per stack (matplotlib-stack, dates, tests, toolchain) instead of one per package, and
  `references.md` gains the hand-off the bot cannot do itself: it does not regenerate the
  pinned files or open a ticket, so its pull request is closed in favour of one that does.

- SCRUM-552 tests the pages. `tests/test_docs.py` fails on a dead relative link, a page
  past 200 lines, an activation table that no longer equals `EXPECTED_ACTIVATIONS`, a
  README that stops linking `references.md`, or a stated coverage floor that disagrees
  with `.coveragerc`; README gains the `references.md` link and the 96 floor.

- SCRUM-554 pins a passing end-to-end pair. `tests/data/passing/{test,sut}.log` is a
  complete 1min run at the table's exact times, and
  `tests/test_validation.py::test_passing_fixture_pair_validates_end_to_end` fails if any
  status flips or the drift record count drops, so the reference run cannot rot silently.

- SCRUM-551 adds `--strict`. `main()` counts a run as failed when any status is
  not true or it reports an error, and `--strict` then exits 2 after the report and
  the CSV are written; no log pair still exits 1. README states the codes and both
  the passing and a failing pair are tested through `main()`.

- SCRUM-556 tests the renderer's helpers. `tests/test_ruleslib.py` pins the version
  floor comparison, the root-relative labels, the placeholder substitution, the config
  and parameter validation, the target shorthand and the SKILL.md front matter, so a
  helper change fails there before it fails a render.

- SCRUM-558 cuts 0.2.0: VERSION, `docs/releases/0.2.0.md` (the scorecard, the 3.12 floor
  and the review line it earned) and its `docs/index.md` entry. README's floor line holds
  96, the passing pair is the one `tests/data/passing/` pins, and the notes cover the
  tests and the approvals since 0.1.6.

---
<!-- from .rules/local/trunk.md -->

## Trunk

`develop` is the trunk and `master` is the release branch.

The default branch moved to `develop` on 2026-12-01: the API reports `default_branch` as `develop`,
at 6c90522, so a clone lands on the maintained tree instead of the four-month-old generation that
`master` (615cd2) still holds.

If the owner prefers a single branch, fast-forward `master` to `develop`'s tip and drop `develop`
instead. Do not leave both as they stand: that is the defect, not a choice, and nothing in the
repository presents `master` as the current tree.

Reason: the epic keeps one entry point on the trunk, and every gate, pin and doc in this onboarding
is written against the surviving module, which only `develop` has.
