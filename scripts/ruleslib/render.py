"""Render the rule layers into the generated targets, and check them for drift (SCRUM-538)."""

from __future__ import annotations

import re
from pathlib import Path

from .config import (
    CONFIG,
    CORE_DIR,
    GROUP_DIR,
    HEADER,
    LOCAL_DIR,
    PLACEHOLDER,
    ROOT,
    STACK_PATH,
    RulesError,
    _label,
    _sha256,
    load_config,
    load_upstream,
    resolve_params,
    stack_text,
    targets,
)
from .layers import core_rules, inventory, overrides


def _substitute(text: str, params: dict[str, str]) -> str:
    """Fill the placeholders of a parameterized layer, failing on one the manifest does not declare."""

    def replace(match: re.Match) -> str:
        name = match.group(1)
        if name not in params:
            raise RulesError(f"unknown parameter '{name}' in the rule text")
        return params[name]

    return PLACEHOLDER.sub(replace, text)


def render_body(root: Path, config: dict, manifest: dict) -> tuple[str, list[str]]:
    """Return the shared rule body and its warnings."""
    params = resolve_params(config, manifest)
    core = core_rules(root, manifest)
    declared, warnings = overrides(root, config, manifest, core)
    stack = stack_text(root, config)
    parts = [
        HEADER.format(
            upstream=config["upstream"], ref=config["ref"], stack=config["stack"]
        )
    ]
    for rule, (label, text) in core.items():
        if rule in declared:
            entry = declared[rule]
            parts.append(
                f"\n---\n<!-- from {label}; overridden, approved at {entry['approved']} -->\n\n"
                f"{entry['text'].strip()}\n\n"
                f"<!-- overridden: {rule} by {entry['by']} ({entry['approved']}) -->\n"
            )
        else:
            parts.append(
                f"\n---\n<!-- from {label} -->\n\n{_substitute(text, params)}\n"
            )
    parts.append(
        f"\n---\n<!-- from {_label(root / STACK_PATH, root)} ({config['stack']}) -->\n\n{_substitute(stack, params)}\n"
    )
    for directory in (GROUP_DIR, LOCAL_DIR):
        for path in sorted((root / directory).glob("*.md")):
            parts.append(
                f"\n---\n<!-- from {_label(path, root)} -->\n\n{path.read_text(encoding='utf-8').strip()}\n"
            )
    return "".join(parts), warnings


def render_targets(root: Path = ROOT) -> tuple[dict[Path, str], list[str]]:
    """Return the expected content of every generated file, and the warnings raised on the way."""
    config = load_config(root)
    manifest = load_upstream(root)
    body, warnings = render_body(root, config, manifest)
    outputs: dict[Path, str] = {}
    for target in targets(config):
        variant = target.get("variant", "rules")
        if variant == "freebuff":
            content = body + inventory(root, target)
        elif variant == "rules":
            content = body
        else:
            raise RulesError(f"unknown target variant '{variant}' in {CONFIG}")
        limit = target.get("limit")
        if limit is not None and len(content) > limit:
            raise RulesError(
                f"{target['path']} is {len(content)} characters; limit is {limit}"
            )
        outputs[root / target["path"]] = content
    return outputs, warnings


def vendored_problems(root: Path, manifest: dict) -> list[str]:
    """Return every vendored file that is missing, untracked or no longer the one that was pinned."""
    problems = []
    files = manifest.get("files", {})
    for relative, expected in files.items():
        path = root / relative
        if not path.is_file():
            problems.append(f"vendored rule file is missing: {relative}")
        elif _sha256(path) != expected:
            problems.append(f"vendored core edited by hand: {Path(relative).name}")
    for name in manifest.get("core", []):
        if f"{CORE_DIR}/{name}" not in files:
            problems.append(f"vendored rule file is not tracked: {CORE_DIR}/{name}")
    return problems


def check(root: Path = ROOT) -> tuple[list[str], list[str]]:
    """Return (problems, warnings) for the copy at `root`: the gate a repository runs in CI."""
    try:
        manifest = load_upstream(root)
        outputs, warnings = render_targets(root)
    except RulesError as error:
        return [str(error)], []
    problems = vendored_problems(root, manifest)
    if not manifest.get("profile"):
        warnings.append(
            f"warning: {STACK_PATH} is hand-written; propose it upstream as a profile"
        )
    for path, content in outputs.items():
        label = _label(path, root)
        if not path.is_file():
            problems.append(f"{label} is missing; run: python scripts/rules.py render")
        elif path.read_text(encoding="utf-8") != content:
            problems.append(
                f"{label} is out of date with its sources; run: python scripts/rules.py render"
            )
    return problems, warnings


def write(root: Path, outputs: dict[Path, str]) -> None:
    """Write every generated file, creating its directory."""
    for path, content in outputs.items():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
        print(f"Wrote {_label(path, root)} ({len(content.encode('utf-8'))} bytes)")


__all__ = [
    "check",
    "render_body",
    "render_targets",
    "vendored_problems",
    "write",
]
