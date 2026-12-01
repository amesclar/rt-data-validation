#!/bin/bash
# Validate every log pair in a directory. The tool pairs TEST-<timestamp>.log with
# SUT-<timestamp>.log itself, so this script only forwards the directory and the
# tool prints one report per pair and exits non-zero when a pair fails.
dir="${1:-logs}"
python3 rt_data_validation.py --dir "$dir"
