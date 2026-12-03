"""The rules renderer, split by phase (SCRUM-538).

`config` reads the copy's state and the paths of its layers, `layers` reads the vendored core,
the declared overrides and the inventory, `render` renders the targets and checks them for
drift, and `sync` vendors a tag of the upstream. `scripts/rules.py` is the command line over
them, so `python scripts/rules.py render|check|sync` behaves exactly as it did before the split.
"""
