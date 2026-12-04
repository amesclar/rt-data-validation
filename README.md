# rt-data-validation

Validates a recorded regatta-timer test run. The test driver writes a plan log
(TEST); the timer writes its own log (SUT). The tool pairs them, checks the
sequences, their durations and every buzzer activation, and reports the timing
drift as a table, a CSV and a chart.

## What it validates

- **Count and sequence**: the number of SUT iterations and their order match the
  TEST plan.
- **Consistency**: every `BuzzerEvent` and `EndEvent` names the sequence its
  `StartEvent` opened.
- **Duration**: a sequence lasts its nominal time within 250 ms.
- **Buzzers**: each expected activation fires with the recorded long and short
  counts, and its drift from the nominal second is reported per event.

## Install

Python 3.12 or newer is required: numpy 2.5.5 and contourpy 1.4.0 declare that floor,
and CI runs the suite on exactly that version.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

`requirements.txt` is the runtime pin file (matplotlib, numpy, pillow,
python-dateutil, six and their transitives). `requirements-dev.txt` adds the
toolchain (`pytest`, `pytest-cov`, `ruff`, `pip-tools`) and is what CI installs.

## Run

Point the tool at a directory of log pairs, or at one pair:

```bash
python3 rt_data_validation.py --dir logs
python3 rt_data_validation.py --test tests/data/test_driver_sample.log --sut tests/data/sut_sample.log
python3 rt_data_validation.py --test tests/data/passing/test.log --sut tests/data/passing/sut.log --strict
```

Exit codes: `1` when no log pair is found, `2` under `--strict` when any run
fails a check (no pair: `1`), and `0` otherwise.

`--dir` pairs `TEST-<timestamp>.log` with `SUT-<timestamp>.log` (the default
directory is `logs`). `--csv` changes the CSV name.

The sample pair in `tests/data/` is a truncated excerpt, so its report names the
buzzers the excerpt does not carry; that is the tool doing its job, not a defect
in the excerpt.

## Outputs

- A console report per pair: `Alignment`, `Count`, `Buzzer`, `Duration`, the
  errors with log line numbers, and drift statistics.
- `drift_results.csv`: `run,version,iteration,label,sec,drift_ms`.
- `drift_analysis.png`: drift per buzzer event, written headless (Agg).

## Tests

```bash
pip install -r requirements-dev.txt
pytest --cov          # the 96 floor lives in .coveragerc
ruff check . && ruff format --check .
```

## Documentation

- [docs/index.md](docs/index.md) — the documentation index.
- [docs/product-requirements.md](docs/product-requirements.md) — inputs, outputs,
  the tolerance and the activation tables.
- [references.md](references.md) — environment setup, the pinned files, the
  Dependabot hand-off and the commands.
- [walkthrough.md](walkthrough.md) — the changes recorded during development.
- [CONTRIBUTING.md](CONTRIBUTING.md) — branches, commits and required checks.

## Licence

MIT. See [LICENSE](LICENSE).
