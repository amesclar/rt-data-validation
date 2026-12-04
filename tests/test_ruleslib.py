"""Tests for the helpers `scripts/ruleslib/` is built from (SCRUM-556).

The renderer used to be checked only by running it against the real rules. These
tests pin the contract of the pieces whose behaviour is easy to change by accident.
"""

import json
from pathlib import Path

import pytest

from scripts.ruleslib.config import (
    RulesError,
    _label,
    _sha256,
    _version,
    load_config,
    resolve_params,
    targets,
)
from scripts.ruleslib.layers import read_skill
from scripts.ruleslib.render import _substitute


def test_version_turns_text_into_a_comparable_tuple():
    assert _version("1.2.3") == (1, 2, 3)
    assert _version("v0.2") == (0, 2)
    # Tuple comparison is the point: 0.10 is newer than 0.9.
    assert _version("0.10") > _version("0.9")


def test_label_is_relative_to_the_root_and_survives_being_outside_it(tmp_path):
    inside = tmp_path / "rules.json"
    assert _label(inside, tmp_path) == "rules.json"
    assert _label(Path("/elsewhere/rules.json"), tmp_path) == "/elsewhere/rules.json"


def test_sha256_changes_with_the_bytes(tmp_path):
    first = tmp_path / "a.txt"
    first.write_text("one")
    second = tmp_path / "b.txt"
    second.write_text("two")
    assert _sha256(first) == _sha256(first)
    assert _sha256(first) != _sha256(second)


def test_substitute_fills_known_parameters_and_rejects_unknown_ones():
    assert _substitute("floor {backend_coverage}", {"backend_coverage": "96"}) == (
        "floor 96"
    )
    with pytest.raises(RulesError, match="unknown parameter 'missing'"):
        _substitute("{missing}", {})


def write_config(tmp_path, config):
    path = tmp_path / "rules.json"
    path.write_text(json.dumps(config))
    return tmp_path


def test_load_config_requires_every_key_and_rejects_unknown_ones(tmp_path):
    with pytest.raises(RulesError, match="missing stack"):
        load_config(write_config(tmp_path, {"upstream": "u", "ref": "r"}))
    with pytest.raises(RulesError, match="unknown key in rules.json: extra"):
        load_config(
            write_config(
                tmp_path,
                {
                    "upstream": "u",
                    "ref": "r",
                    "stack": "s",
                    "params": {},
                    "targets": [],
                    "extra": 1,
                },
            )
        )


def test_targets_accepts_a_bare_path_and_its_object_form():
    config = {"targets": ["AGENTS.md", {"path": "GEMINI.md", "variant": "rules"}]}
    assert targets(config) == [
        {"path": "AGENTS.md", "variant": "rules"},
        {"path": "GEMINI.md", "variant": "rules"},
    ]


def test_targets_rejects_a_target_without_a_path():
    with pytest.raises(RulesError, match="neither a path nor an object"):
        targets({"targets": [{"variant": "rules"}]})


def test_resolve_params_applies_types_defaults_and_the_upstream_floor():
    manifest = {
        "params": {
            "backend_coverage": {"type": "integer", "min": 90, "default": 90},
            "label": {"type": "string", "required": True},
            "note": {"type": "string", "default": "none"},
        }
    }
    resolved = resolve_params(
        {"params": {"backend_coverage": 96, "label": "hello"}}, manifest
    )
    assert resolved == {"backend_coverage": "96", "label": "hello", "note": "none"}


def test_resolve_params_rejects_below_the_floor_a_bool_and_an_unknown_name():
    manifest = {
        "params": {"backend_coverage": {"type": "integer", "min": 90, "default": 90}}
    }
    with pytest.raises(RulesError, match="the upstream floor is 90"):
        resolve_params({"params": {"backend_coverage": 80}}, manifest)
    with pytest.raises(RulesError, match="must be an integer"):
        resolve_params({"params": {"backend_coverage": True}}, manifest)
    with pytest.raises(RulesError, match="unknown parameter in rules.json: nope"):
        resolve_params({"params": {"nope": "x"}}, manifest)


def test_resolve_params_requires_a_required_parameter():
    manifest = {"params": {"label": {"type": "string", "required": True}}}
    with pytest.raises(RulesError, match="'label' is required"):
        resolve_params({}, manifest)


def test_read_skill_returns_the_front_matter_fields_it_knows(tmp_path):
    skill = tmp_path / "SKILL.md"
    skill.write_text(
        "---\nname: rules\ndescription: Rendering the rules\nowner: someone\n---\nbody\n"
    )
    assert read_skill(skill) == {
        "name": "rules",
        "description": "Rendering the rules",
    }
    plain = tmp_path / "PLAIN.md"
    plain.write_text("no front matter\n")
    assert read_skill(plain) == {}
