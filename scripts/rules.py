"""Render the AI tool rule files from the pinned rule layers (SCRUM-421, SCRUM-538).

The rules are layered, and this script is the only thing that reads all of them:

  - `.rules/core/*.md`   vendored from the upstream `ai-rules` repository at the tag named in
                         `rules.json`; byte-identical to the tag, never edited here.
  - `.rules/stack.md`    the upstream profile for the stack this repository selected. It holds the
                         toolchain commands the stack-blind core leaves to "your gates".
  - `.rules/group/*.md`  rules this development group added on top of the core.
  - `.rules/local/*.md`  rules only this repository needs.

`rules.json` is the state of the copy: the upstream, the pinned ref, the stack, the parameters, the
targets and the declared overrides. `.rules/upstream.json` is the upstream manifest at that tag with the
sha256 of every vendored file, and it is the only place an override permission or a parameter floor is
read from, so a copy cannot grant itself a permission the pinned upstream version did not ship.

The core and profile layers are parameterized (`{project_key}`, `{trunk}`, ...); group and local text is
inserted verbatim, so braces there mean what they say.

The phases live in `ruleslib/`, so no file here is over the review's size mark (SCRUM-538):
`config.py` reads the copy's state, `layers.py` reads the layers, `render.py` renders and checks
them, and `sync.py` vendors a tag.

Usage:
    python scripts/rules.py sync [REF]   # vendor REF (default: the pinned one), then render
    python scripts/rules.py render       # rewrite every generated target
    python scripts/rules.py check        # exit 1 on drift, a bad override, a bad parameter or no stack
"""

from __future__ import annotations

import sys
from pathlib import Path

from ruleslib.config import ROOT, USAGE, RulesError
from ruleslib.render import check, render_targets, write
from ruleslib.sync import sync


def main(argv: list[str] | None = None, root: Path = ROOT) -> int:
    """Run one command, printing every problem and exiting 1 when there is one."""
    argv = list(sys.argv[1:] if argv is None else argv)
    command = argv[0] if argv else "render"
    try:
        if command == "check":
            problems, warnings = check(root)
            for warning in warnings:
                print(warning)
            for problem in problems:
                print(f"FAIL {problem}")
            if problems:
                print(f"{len(problems)} problem(s)")
                return 1
            print("OK")
            return 0
        if command == "sync":
            for line in sync(root, argv[1] if len(argv) > 1 else None):
                print(line)
            print("OK")
            return 0
        if command == "render":
            outputs, warnings = render_targets(root)
            write(root, outputs)
            for warning in warnings:
                print(warning)
            print("OK")
            return 0
    except RulesError as error:
        print(f"FAIL {error}")
        print("1 problem(s)")
        return 1
    print(USAGE)
    return 2


if __name__ == "__main__":
    sys.exit(main())
