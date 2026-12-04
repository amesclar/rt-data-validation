- [References](#references)
	- [Run](#run)
	- [Python](#python)
		- [Activate Virtual Environment](#activate-virtual-environment)
		- [Run Tests](#run-tests)
		- [Create Virtual Environment](#create-virtual-environment)
		- [Install Dependencies](#install-dependencies)
		- [Capture Dependencies](#capture-dependencies)
		- [Deactivate Virtual Environment](#deactivate-virtual-environment)
		- [Install venv](#install-venv)
		- [Install pip](#install-pip)

# References

## Run

```bash
source .venv/bin/activate
python3 rt_data_validation.py --dir logs
# python3 rt_data_validation.py --sut tests/data/sut_sample.log --test tests/data/test_driver_sample.log
# python3 rt_data_validation.py --sut tests/data/SUT-cycle-sample.log --test tests/data/TEST-cycle-sample.log
```

## Python

### Activate Virtual Environment

```bash
source .venv/bin/activate
```

### Run Tests

The gate is the command `.rules/stack.md` names; the 80 floor lives in `.coveragerc`.

```bash
pytest --cov
```

### Create Virtual Environment

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### Install Dependencies

```bash
pip install --no-cache-dir -r requirements.txt          # runtime only
pip install --no-cache-dir -r requirements-dev.txt      # runtime plus the toolchain
```

### Regenerate the Pinned Files

```bash
pip install -r requirements-dev.txt
pip-compile --quiet --upgrade --no-header --no-emit-index-url --no-emit-trusted-host --no-strip-extras requirements.in
pip-compile --quiet --upgrade --no-header --no-emit-index-url --no-emit-trusted-host --no-strip-extras requirements-dev.in
pytest tests/test_pins.py
```

### Dependabot Hand-off

Dependabot opens one pull request per group in `.github/dependabot.yml`
(`matplotlib-stack`, `dates`, `tests`, `toolchain`) and one for the workflow actions
(SCRUM-557). It does not regenerate the pinned files, open a ticket or run the gate,
so each bot pull request is closed in favour of a ticket that does the work:

1. Open a task ticket naming the bumps, and the advisory behind them if there is one.
2. Branch `fix/SCRUM-<n>-<description>` from `develop`.
3. Bump the pin in `requirements.in` or `requirements-dev.in` — never in the `.txt`
   files, which are generated — or the action version in the workflow.
4. Regenerate both pinned files with the commands above, then run the gate locally:
   `python scripts/rules.py check`, `pip-audit -r requirements-dev.txt` and
   `pytest --cov`.
5. Open the ticket's pull request; once it is merged, close the bot's pull request
   with a note pointing at the merge and delete its branch.

### Deactivate Virtual Environment

```bash
deactivate
```

### Install venv

```bash
sudo apt update
sudo apt install python3-venv
```

### Install pip

```bash
sudo apt update
sudo apt install python3-pip
```
