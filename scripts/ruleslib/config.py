"""The copy's state: `rules.json`, the upstream manifest and the layers' paths (SCRUM-538)."""

from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path

GENERATOR_VERSION = "0.1.0"
ROOT = Path(__file__).resolve().parents[2]

CONFIG = Path("rules.json")
CORE_DIR = Path(".rules/core")
STACK_PATH = Path(".rules/stack.md")
MANIFEST_PATH = Path(".rules/upstream.json")
GROUP_DIR = Path(".rules/group")
LOCAL_DIR = Path(".rules/local")

CONFIG_KEYS = {
    "$comment",
    "upstream",
    "ref",
    "stack",
    "params",
    "targets",
    "overrides",
    "note",
}
REQUIRED_KEYS = ("upstream", "ref", "stack", "params", "targets")

PLACEHOLDER = re.compile(r"\{([a-z][a-z0-9_]*)\}")
RULE_ID = re.compile(r"<!--\s*rule:\s*([a-z][a-z0-9-]*)\s*-->")

USAGE = "usage: python scripts/rules.py [sync [REF] | render | check]"

HEADER = """\
<!-- GENERATED FILE. Do not edit by hand. -->
<!-- Source of truth: the .rules/ layers (core at {upstream} {ref}, stack {stack}, then group and local).
     Change a rule there, then run: python scripts/rules.py render -->

# Project rules for AI coding tools

You must follow every rule below for every task, without waiting to be asked. Every agent tool this
repository supports reads the same generated body.
"""


class RulesError(Exception):
    """A configuration or source problem that stops render or sync."""


def _read_json(path: Path) -> dict:
    """Return the JSON object at `path`, or raise a RulesError naming it."""
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError as error:
        raise RulesError(f"{path} does not exist") from error
    except json.JSONDecodeError as error:
        raise RulesError(f"{path} is not valid JSON: {error}") from error


def _sha256(path: Path) -> str:
    """Return the hex sha256 of a file."""
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _label(path: Path, root: Path = ROOT) -> str:
    """Return a path relative to the project root, or the path itself when it is outside it."""
    try:
        return str(path.relative_to(root))
    except ValueError:
        return str(path)


def _version(value: object) -> tuple[int, ...]:
    """Return `'1.2.3'` as `(1, 2, 3)`, for a generator floor comparison."""
    return tuple(int(part) for part in re.findall(r"\d+", str(value)))


def load_config(root: Path = ROOT) -> dict:
    """Return `rules.json`, validated for the keys every command needs."""
    config = _read_json(root / CONFIG)
    missing = [key for key in REQUIRED_KEYS if key not in config]
    if missing:
        raise RulesError(f"{CONFIG} is missing {', '.join(missing)}")
    unknown = sorted(set(config) - CONFIG_KEYS)
    if unknown:
        raise RulesError(f"unknown key in {CONFIG}: {', '.join(unknown)}")
    return config


def load_upstream(root: Path = ROOT) -> dict:
    """Return the vendored upstream manifest, which `sync` writes."""
    path = root / MANIFEST_PATH
    if not path.is_file():
        raise RulesError(
            f"{MANIFEST_PATH} is missing. Run: python scripts/rules.py sync"
        )
    return _read_json(path)


def targets(config: dict) -> list[dict]:
    """Return the target list, allowing a bare path as shorthand for the `rules` variant."""
    result = []
    for entry in config["targets"]:
        if isinstance(entry, str):
            result.append({"path": entry, "variant": "rules"})
        elif isinstance(entry, dict) and entry.get("path"):
            result.append({"variant": "rules", **entry})
        else:
            raise RulesError(
                f"a target in {CONFIG} is neither a path nor an object with one"
            )
    return result


def resolve_params(config: dict, manifest: dict) -> dict[str, str]:
    """Return every parameter as text, applying defaults, types and the upstream floors."""
    schema = manifest.get("params", {})
    values = config.get("params", {})
    unknown = sorted(set(values) - set(schema))
    if unknown:
        raise RulesError(f"unknown parameter in {CONFIG}: {', '.join(unknown)}")
    resolved: dict[str, str] = {}
    for name, spec in schema.items():
        if name in values:
            value = values[name]
            if spec.get("type") == "integer":
                if not isinstance(value, int) or isinstance(value, bool):
                    raise RulesError(f"parameter '{name}' must be an integer")
                floor = spec.get("min")
                if floor is not None and value < floor:
                    raise RulesError(
                        f"parameter '{name}' is {value}; the upstream floor is {floor}"
                    )
            elif not isinstance(value, str):
                raise RulesError(f"parameter '{name}' must be a string")
            resolved[name] = str(value)
        elif spec.get("required"):
            raise RulesError(f"parameter '{name}' is required by the upstream manifest")
        else:
            resolved[name] = str(spec.get("default", ""))
    return resolved


def stack_text(root: Path, config: dict) -> str:
    """Return the profile for the configured stack, or fail with why the gates are undefined."""
    stack = config.get("stack")
    if not stack:
        raise RulesError("stack is not set in rules.json: the gates are undefined")
    path = root / STACK_PATH
    if not path.is_file():
        raise RulesError(f"no stack profile for '{stack}': the gates are undefined")
    return path.read_text(encoding="utf-8").strip()
