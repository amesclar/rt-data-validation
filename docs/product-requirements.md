# Product requirements — Regatta Timer data validation

`rt_data_validation.py` (referred to below as **the tool**) compares a test driver
log against the regatta timer's own log and reports whether the timer ran the
sequences it was driven to run, at the right times, with the right buzzers.

This page describes the tool that exists in this repository. The retired first
generation (`rt-data-validation.py`, `validateTestRun.py`, `run-validation.sh`, the
XML expectation format and the `test_data/*.xml` fixtures) is **not** part of the
product; it survives only on `master` as a release snapshot. The current
generation validates the two log formats below, line by line.

## Runtime

Python 3.12 or newer. numpy 2.5.5 and contourpy 1.4.0 declare that floor, and CI runs
the suite on exactly that version; a test fails when this line and the pins disagree.

## Inputs

A run is one **test plan log** (TEST) and one **timer log** (SUT), either passed
with `--test` and `--sut` or discovered as the pair `TEST-<timestamp>.log` with
`SUT-<timestamp>.log` in `--dir` (default `logs`).

Every record line is a JUnit-style `<testcase>` fragment prefixed by the log
timestamp. The prefix is `[YYYY-MM-DD HH:MM:SS.` and the fractional second is
optional; the tool accepts one to six digits (or none) and pads to microseconds.

### TEST log

| element | attributes the tool reads | meaning |
| ------- | ------------------------- | ------- |
| `TestStart` | `testsequence` | a sequence (1, 2, 3 or 5, logged as `1min` … `5min`) starts a new iteration |
| `TestStart` | `iteration` | the driver's iteration number (optional, shown as `?` when absent) |

```
[2025-12-22 09:00:00. <testcase classname="TestStart" testsequence="1" iteration="1" elapsed="0" type="Start"/>
```

Other records (`AutoCycleStart`, `TestEnd`, `SequenceComplete`, `AutoCycleEnd`)
are line noise to the validator; the tool skips lines it does not recognise.

### SUT log

| element | attributes the tool reads | meaning |
| ------- | ------------------------- | ------- |
| `StartEvent` | `whichtest` | the sequence the timer started (`1min` … `5min`) |
| `BuzzerEvent` | `whichtest`, `elapsed`, `longcount`, `shortcount` | a buzzer fired at `elapsed` seconds into the sequence |
| `EndEvent` | `whichtest` | the sequence ended |

```
[2025-12-22 09:00:01. <testcase classname="BuzzerEvent" whichtest="1min" elapsed="30" longcount="0" shortcount="3"/>
```

A `BuzzerEvent` or `EndEvent` whose `whichtest` disagrees with the open
`StartEvent` is a label-consistency failure.

## Outputs

| output | content |
| ------ | ------- |
| console report | one `VALIDATION REPORT (v<VERSION>): <run>` per pair, with `Alignment`, `Count`, `Buzzer` and `Duration` PASS/FAIL, the errors found, the drift statistics and, for several runs, the consolidated statistics |
| `drift_results.csv` | one row per validated buzzer: `run,version,iteration,label,sec,drift_ms` |
| `drift_analysis.png` | drift per buzzer event, with a zero line; written headless with matplotlib's `Agg` backend |
| exit status | `0` when at least one pair was validated; `1` when no pair was found, after printing which |

The report header and the CSV carry `VERSION`, read from the `VERSION` file. A
release edits that file and nothing else.

## Timing tolerance

The duration of a sequence must be within **250 ms** of the sequence length
(1 min, 2 min, 3 min or 5 min). The bound is 0.25 s on either side: exactly
0.25 s passes and 0.250001 s fails.

Why 250 ms: the log timestamps carry milliseconds, so a correct run differs by a
few milliseconds from the nominal length, and scheduler jitter adds a little more;
250 ms absorbs that without accepting anything close to a second. The recorded logs
show a 1.1 s drift, and the walkthrough records it as a failure.

Drift is reported separately: for each buzzer, `drift_ms` is the logged timestamp
minus the `StartEvent` timestamp plus `elapsed`, and it is expected to be near zero.

## Buzzer activation

The timer fires a long buzzer (400 ms) and a short buzzer (150 ms) at fixed
points. The tables below are the expected `longcount`/`shortcount` per sequence
and `elapsed` second; they are the tables in the code (`EXPECTED_ACTIVATIONS`).

### 1min

| seconds | long count | short count |
| ------- | ---------- | ----------- |
| 0 | 1 | 0 |
| 30 | 0 | 3 |
| 40 | 0 | 2 |
| 50 | 0 | 1 |
| 55 | 0 | 1 |
| 56 | 0 | 1 |
| 57 | 0 | 1 |
| 58 | 0 | 1 |
| 59 | 0 | 1 |
| 60 | 1 | 0 |

### 2min

| seconds | long count | short count |
| ------- | ---------- | ----------- |
| 0 | 2 | 0 |
| 30 | 1 | 3 |
| 60 | 1 | 0 |
| 90 | 0 | 3 |
| 100 | 0 | 2 |
| 110 | 0 | 1 |
| 115 | 0 | 1 |
| 116 | 0 | 1 |
| 117 | 0 | 1 |
| 118 | 0 | 1 |
| 119 | 0 | 1 |
| 120 | 1 | 0 |

### 3min

| seconds | long count | short count |
| ------- | ---------- | ----------- |
| 0 | 3 | 0 |
| 60 | 2 | 0 |
| 90 | 1 | 3 |
| 120 | 1 | 0 |
| 150 | 0 | 3 |
| 160 | 0 | 2 |
| 170 | 0 | 1 |
| 175 | 0 | 1 |
| 176 | 0 | 1 |
| 177 | 0 | 1 |
| 178 | 0 | 1 |
| 179 | 0 | 1 |
| 180 | 1 | 0 |

### 5min

A five-minute sequence sounds only at the whole-minute marks.

| seconds | long count | short count |
| ------- | ---------- | ----------- |
| 0 | 1 | 0 |
| 60 | 1 | 0 |
| 240 | 1 | 0 |
| 300 | 1 | 0 |

### 3min

| seconds | long count | short count |
| ------- | ---------- | ----------- |
| 0 | 3 | 0 |
| 60 | 2 | 0 |
| 90 | 1 | 3 |
| 120 | 1 | 0 |
| 150 | 0 | 3 |
| 160 | 0 | 2 |
| 170 | 0 | 1 |
| 175 | 0 | 1 |
| 176 | 0 | 1 |
| 177 | 0 | 1 |
| 178 | 0 | 1 |
| 179 | 0 | 1 |
| 180 | 1 | 0 |

### 5min

| seconds | long count | short count |
| ------- | ---------- | ----------- |
| 0 | 1 | 0 |
| 60 | 1 | 0 |
| 240 | 1 | 0 |
| 300 | 1 | 0 |

## Hardware context the records assume

The timer drives buzzers through the rt-testFW test driver. The logs identify a
sequence only by `whichtest` (`1min`, `2min`, `3min`, `5min`) and a buzzer by
`elapsed`, `longcount` and `shortcount`; the buzzer durations are the 400 ms long
and 150 ms short above. The tool needs no hardware: a recorded pair is enough.

The firmware's pin mapping, wiring and board configuration are **out of scope**.
Nothing in this repository defines them, and the tool reads neither.

Also out of scope: the driver's physical timing accuracy beyond these tables, the
XML expectation format and the JUnit wrapper path, and the Dockerfile (removed with
the retired container).
