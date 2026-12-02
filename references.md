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
