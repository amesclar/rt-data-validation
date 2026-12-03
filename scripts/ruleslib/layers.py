"""Read the rule layers: the vendored core, the overrides and the inventory (SCRUM-538)."""

from __future__ import annotations

from pathlib import Path

from .config import (
    CONFIG,
    CORE_DIR,
    RULE_ID,
    RulesError,
    _label,
    _read_json,
    _sha256,
)


def core_rules(root: Path, manifest: dict) -> dict[str, tuple[str, str]]:
    """Return rule id -> (file label, text), in the upstream manifest's order."""
    rules: dict[str, tuple[str, str]] = {}
    for name in manifest.get("core", []):
        path = root / CORE_DIR / name
        if not path.is_file():
            raise RulesError(f"vendored core file is missing: {_label(path, root)}")
        text = path.read_text(encoding="utf-8").strip()
        found = RULE_ID.search(text)
        if not found:
            raise RulesError(f"vendored core file has no rule id: {_label(path, root)}")
        rule = found.group(1)
        if rule in rules:
            raise RulesError(f"two core files carry the rule id '{rule}'")
        rules[rule] = (_label(path, root), text)
    if not rules:
        raise RulesError("the upstream manifest lists no core files")
    return rules


def overrides(
    root: Path, config: dict, manifest: dict, core: dict[str, tuple[str, str]]
) -> tuple[dict, list[str]]:
    """Return the declared overrides and the warnings they raise, or fail on one they may not make."""
    declared: dict[str, dict] = {}
    warnings: list[str] = []
    allowed = set(manifest.get("overridable", []))
    for entry in config.get("overrides", []):
        rule = entry.get("rule", "")
        if rule not in core:
            raise RulesError(
                f"override names a rule the upstream does not ship: {rule}"
            )
        if rule not in allowed:
            raise RulesError(f"rule is not overridable upstream: {rule}")
        for key in ("text", "by", "approved"):
            if not entry.get(key):
                raise RulesError(f"override for '{rule}' has no {key}")
        base = entry.get("base_sha")
        if not base:
            raise RulesError(
                f"override for '{rule}' has no base_sha: name the file it was approved against"
            )
        label, _ = core[rule]
        if base != _sha256(root / label):
            warnings.append(
                f"warning: {rule} changed upstream since the override was approved ({entry['approved']}); re-check it"
            )
        declared[rule] = entry
    return declared, warnings


def read_skill(path: Path) -> dict[str, str]:
    """Return the `name` and `description` fields of a SKILL.md front matter block."""
    fields: dict[str, str] = {}
    text = path.read_text(encoding="utf-8")
    if text.startswith("---"):
        front = text.split("---", 2)[1]
        for line in front.splitlines():
            key, separator, value = line.partition(":")
            if separator and key.strip() in {"name", "description"}:
                fields[key.strip()] = value.strip()
    return fields


def _hook_lines(path: Path, root: Path) -> list[str]:
    """Describe each hook of a Kiro hook file without copying its absolute-path command."""
    data = _read_json(path)
    lines = []
    for hook in data.get("hooks", []):
        name = hook.get("name", "hook")
        trigger = hook.get("trigger", "unknown")
        description = hook.get("description", "")
        lines.append(
            f"- `{_label(path, root)}` ({trigger}): {name}. {description}".rstrip()
        )
    return lines


def inventory(root: Path, target: dict) -> str:
    """Return the Freebuff workflow inventory the target asks for, from the paths in `rules.json`."""
    options = target.get("inventory", {})
    parts = [
        "\n---\n\n# Workflow inventory for Freebuff\n\n",
        "Freebuff has no project hooks and does not discover a workflow on its own: this section is generated\n",
        f"from the paths `{CONFIG}` names.\n",
    ]
    if "skills" in options:
        directory = root / options["skills"]
        where = options["skills"]
        parts.append(
            f"\n## Skills\n\nFreebuff loads these from `{where}`; do not copy them somewhere else.\n"
            "Load one when the task matches its description.\n\n"
        )
        for path in sorted(directory.glob("*/SKILL.md")):
            fields = read_skill(path)
            name = fields.get("name", path.parent.name)
            parts.append(
                f"- `{name}` — {fields.get('description', '')} (`{_label(path, root)}`)\n"
            )
    if "hooks" in options:
        directory = root / options["hooks"]
        parts.append("\n## Post-task hooks\n\n")
        for path in sorted(directory.glob("*.json")):
            parts.extend(f"{line}\n" for line in _hook_lines(path, root))
    return "".join(parts)
