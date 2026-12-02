<!-- profile: python-cli -->
# Stack profile: Python command-line tool with runtime dependencies

Supplies the commands the stack-blind rules leave to "your gates", for one Python tool that reads
recorded logs, writes a CSV and a PNG, and pins the runtime dependencies a run needs.

## Gates

```bash
ruff check . && ruff format --check .    # lint and formatting
pytest --cov                             # tests, threshold in .coveragerc
pip-audit -r requirements-dev.txt        # toolchain audit, when the pins change
python scripts/rules.py check            # this copy's rules are current
```

`docker build .` proves the container runs the tool on a sample pair; run it before a release rather
than on every change. Run the plot headless in a test, so a broken plotting path fails the gate
rather than a release.

## Tests

- `pytest` over `tests/`, one test module per source module.
- Every test builds its own log pair as text in a temporary directory. No test reads the author's
  recorded logs, and none needs a display: matplotlib selects Agg before pyplot is imported.
- The 250 ms duration tolerance is asserted at the boundary and just past it, and a malformed line is
  a test rather than an assumption.

## Dependencies

- This tool has runtime dependencies, unlike a standard-library-only script: `requirements.txt` pins
  matplotlib, numpy, pillow, python-dateutil, six and their transitives, and that file is what a run
  needs.
- `requirements-dev.txt` pins the toolchain on top of them; CI installs that file, not the runtime
  pins alone.
