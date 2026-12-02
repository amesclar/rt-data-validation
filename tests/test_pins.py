"""The compiled pin files must match their .in inputs (SCRUM-464).

``requirements.in`` and ``requirements-dev.in`` are the sources; ``requirements.txt``
and ``requirements-dev.txt`` are their compiled copies (see ``references.md`` for
the pip-compile command). Editing a direct pin on either side of a pair breaks it,
and these tests fail until the pair is regenerated.
"""

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PAIRS = (
    ("requirements.in", "requirements.txt"),
    ("requirements-dev.in", "requirements-dev.txt"),
)
PIN = re.compile(r"^(?P<name>[A-Za-z0-9][A-Za-z0-9._-]*)==(?P<version>[^\s;]+)$")
TOOLCHAIN = {
    "pytest",
    "pytest-cov",
    "coverage",
    "ruff",
    "pluggy",
    "iniconfig",
    "pygments",
}


def normalized(name):
    return re.sub(r"[-_.]+", "-", name).lower()


def read_pins(name):
    refs, pins = [], {}
    for number, raw in enumerate((ROOT / name).read_text().splitlines(), 1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("-r "):
            refs.append(line[3:].strip())
            continue
        match = PIN.match(line)
        assert match, f"{name}:{number}: {line!r} is not an exact pin"
        key = normalized(match["name"])
        assert key not in pins, f"{name}:{number}: {match['name']} is pinned twice"
        pins[key] = (match["name"], match["version"])
    return refs, pins


def assert_matches(input_name, compiled_name):
    _, wanted = read_pins(input_name)
    _, compiled = read_pins(compiled_name)
    missing = [wanted[key][0] for key in wanted if key not in compiled]
    assert not missing, f"{compiled_name} dropped {missing}"
    drift = [
        f"{compiled[key][0]} {wanted[key][1]} -> {compiled[key][1]}"
        for key in wanted
        if compiled[key][1] != wanted[key][1]
    ]
    assert not drift, f"{compiled_name} drifted from {input_name}: {drift}"


def test_runtime_pins_match_their_input():
    assert_matches(*PAIRS[0])


def test_toolchain_pins_match_their_input():
    assert_matches(*PAIRS[1])


def test_toolchain_extends_the_runtime_pins():
    input_refs, _ = read_pins("requirements-dev.in")
    compiled_refs, _ = read_pins("requirements-dev.txt")
    assert input_refs == ["requirements.in"]
    assert compiled_refs == ["requirements.txt"]


def test_toolchain_packages_stay_out_of_the_runtime_pins():
    _, runtime = read_pins("requirements.txt")
    leaked = sorted(key for key in runtime if key in TOOLCHAIN)
    assert not leaked, f"requirements.txt pins toolchain packages: {leaked}"
