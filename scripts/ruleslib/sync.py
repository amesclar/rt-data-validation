"""Vendor a tag of the upstream into `.rules/`, then render (SCRUM-538)."""

from __future__ import annotations

import contextlib
import json
import os
import shutil
import subprocess
import tempfile
from collections.abc import Iterator
from pathlib import Path

from .config import (
    CONFIG,
    CORE_DIR,
    GENERATOR_VERSION,
    MANIFEST_PATH,
    ROOT,
    STACK_PATH,
    RulesError,
    _label,
    _read_json,
    _sha256,
    _version,
    load_config,
)
from .render import render_targets, write


@contextlib.contextmanager
def upstream_tree(root: Path, upstream: str, ref: str) -> Iterator[Path]:
    """Yield the upstream tree at `ref`: a local directory, or a shallow clone of a git URL."""
    if "://" not in upstream and not upstream.startswith("git@"):
        candidate = Path(upstream)
        source = candidate if candidate.is_absolute() else root / candidate
        if not source.is_dir():
            raise RulesError(f"the upstream is not a directory: {upstream}")
        version = f"v{_read_json(source / 'manifest.json').get('version', '')}"
        if version != ref:
            raise RulesError(
                f"{upstream} carries {version}, not {ref}: a copy vendors the tag it names"
            )
        yield source
        return
    git = shutil.which("git")
    if git is None:
        raise RulesError("git is not installed, so the upstream cannot be fetched")
    with tempfile.TemporaryDirectory(prefix="rules-sync-") as workspace:
        target = Path(workspace) / "upstream"
        environment = {**os.environ, "GIT_TERMINAL_PROMPT": "0"}
        completed = subprocess.run(
            [
                git,
                "clone",
                "--depth",
                "1",
                "--branch",
                ref,
                "--quiet",
                upstream,
                str(target),
            ],
            capture_output=True,
            text=True,
            env=environment,
            check=False,
        )
        if completed.returncode != 0:
            detail = completed.stderr.strip().splitlines()
            raise RulesError(
                f"cannot fetch {upstream} at {ref}: {detail[-1] if detail else 'git failed'}"
            )
        yield target


def sync(root: Path = ROOT, ref: str | None = None) -> list[str]:
    """Vendor the upstream at `ref` into `.rules/`, record it, and rewrite every target."""
    config = load_config(root)
    ref = ref or config["ref"]
    if not ref.startswith("v"):
        raise RulesError(f"a pinned ref is a tag, like v0.1.0; got '{ref}'")
    with upstream_tree(root, config["upstream"], ref) as source:
        manifest = _read_json(source / "manifest.json")
        if f"v{manifest.get('version', '')}" != ref:
            raise RulesError(f"{ref} carries version {manifest.get('version')}")
        if _version(GENERATOR_VERSION) < _version(manifest.get("generator", "0")):
            raise RulesError(
                f"{ref} needs generator {manifest['generator']}; this copy has {GENERATOR_VERSION}"
            )
        core_dir = root / CORE_DIR
        core_dir.mkdir(parents=True, exist_ok=True)
        for stale in core_dir.glob("*.md"):
            stale.unlink()
        files: dict[str, str] = {}
        for name in manifest.get("core", []):
            source_file = source / "core" / name
            if not source_file.is_file():
                raise RulesError(
                    f"the upstream manifest lists a missing file: core/{name}"
                )
            destination = core_dir / name
            shutil.copyfile(source_file, destination)
            files[_label(destination, root)] = _sha256(destination)
        stack = config["stack"]
        stack_path = root / STACK_PATH
        profile = None
        previous = (
            _read_json(root / MANIFEST_PATH) if (root / MANIFEST_PATH).is_file() else {}
        )
        if stack in manifest.get("profiles", []):
            source_file = source / "profiles" / f"{stack}.md"
            if not source_file.is_file():
                raise RulesError(
                    f"the upstream lists the profile {stack} but ships no file for it"
                )
            stack_path.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source_file, stack_path)
            files[_label(stack_path, root)] = _sha256(stack_path)
            profile = f"profiles/{stack}.md"
        elif stack_path.is_file() and previous.get("profile"):
            # The old profile described a different stack; a hand-written one is the group's own file.
            stack_path.unlink()
        vendored = {
            "url": config["upstream"],
            "ref": ref,
            "version": manifest.get("version"),
            "generator": manifest.get("generator", GENERATOR_VERSION),
            "core": manifest.get("core", []),
            "profile": profile,
            "files": files,
            "overridable": manifest.get("overridable", []),
            "params": manifest.get("params", {}),
        }
        (root / MANIFEST_PATH).write_text(
            json.dumps(vendored, indent=2) + "\n", encoding="utf-8"
        )
        config["ref"] = ref
        (root / CONFIG).write_text(
            json.dumps(config, indent=2) + "\n", encoding="utf-8"
        )
        warnings: list[str] = []
        if stack_path.is_file():
            outputs, warnings = render_targets(root)
            write(root, outputs)
    summary = [f"vendored {len(files)} file(s) at {ref}"]
    if profile is None:
        summary.append(
            f"warning: no stack profile for '{stack}' upstream: write {STACK_PATH} with your gate commands"
        )
    return summary + warnings
