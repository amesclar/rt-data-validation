"""The compiled pin files must be what pip-compile produces (SCRUM-481).

``requirements.in`` and ``requirements-dev.in`` are the sources; the two ``.txt``
files are pip-compile runs of them with the flags below, also recorded in
``references.md``. Recompiling makes a hand edit to any pin, direct or transitive,
fail until the pair is regenerated.
"""

import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FLAGS = (
    "--quiet",
    "--upgrade",
    "--no-header",
    "--no-emit-index-url",
    "--no-emit-trusted-host",
    "--no-strip-extras",
)
TOOLCHAIN = {
    "pytest",
    "pytest-cov",
    "coverage",
    "ruff",
    "pluggy",
    "iniconfig",
    "pygments",
    "pip-tools",
    "build",
    "click",
    "pyproject-hooks",
    "wheel",
}


def pip_compile():
    bundled = Path(sys.executable).with_name("pip-compile")
    if bundled.exists():
        return str(bundled)
    return shutil.which("pip-compile")


def compiled(input_name):
    tool = pip_compile()
    assert tool, "pip-compile is missing; install requirements-dev.txt"
    with tempfile.TemporaryDirectory() as tmp:
        output = Path(tmp) / "pins.txt"
        result = subprocess.run(
            [tool, *FLAGS, "--output-file", str(output), input_name],
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=False,
        )
        assert result.returncode == 0, result.stderr
        return output.read_text()


def test_runtime_pins_are_what_pip_compile_produces():
    generated = compiled("requirements.in")
    committed = (ROOT / "requirements.txt").read_text()
    assert generated == committed, "requirements.txt drifted; regenerate it"


def test_toolchain_pins_are_what_pip_compile_produces():
    generated = compiled("requirements-dev.in")
    committed = (ROOT / "requirements-dev.txt").read_text()
    assert generated == committed, "requirements-dev.txt drifted; regenerate it"


def test_coverage_floor_is_declared_once():
    """`rules.json` and `.coveragerc` must state the same floor (SCRUM-550)."""
    declared = json.loads((ROOT / "rules.json").read_text())["params"][
        "backend_coverage"
    ]
    match = re.search(
        r"^fail_under\s*=\s*(\d+)\s*$",
        (ROOT / ".coveragerc").read_text(),
        re.MULTILINE,
    )
    assert match, ".coveragerc must declare fail_under"
    assert declared == int(match.group(1)), (
        "rules.json backend_coverage and .coveragerc fail_under disagree"
    )


def test_toolchain_packages_stay_out_of_the_runtime_pins():
    names = {
        line.split("==")[0].split("[")[0].strip().lower()
        for line in (ROOT / "requirements.txt").read_text().splitlines()
        if "==" in line and not line.strip().startswith("#")
    }
    leaked = sorted(names & TOOLCHAIN)
    assert not leaked, f"requirements.txt pins toolchain packages: {leaked}"
