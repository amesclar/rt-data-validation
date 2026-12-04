"""Tests for the log parser and the validation report (SCRUM-461).

The module used to be checked in at the repository root. D1 moves it under
``tests/`` with the data it reads, and adds the cases the spec's Validation
tests section names but the original seven did not: the tolerant timestamp
prefix, the 250 ms duration tolerance at its boundary and just past it, drift
arithmetic against a hand-built pair, and the CSV column contract.
"""

import csv
from datetime import datetime
from pathlib import Path

import matplotlib
import matplotlib.pyplot as plt
import pytest
from PIL import Image

from rt_data_validation import (
    VERSION,
    discover_log_pairs,
    generate_plot,
    main,
    parse_log_line,
    print_stats,
    run_validation,
)

ONE_MIN_TABLE = [
    (0, 1, 0),
    (30, 0, 3),
    (40, 0, 2),
    (50, 0, 1),
    (55, 0, 1),
    (56, 0, 1),
    (57, 0, 1),
    (58, 0, 1),
    (59, 0, 1),
    (60, 1, 0),
]


def write_pair(tmp_path, sut_lines, test_lines=None):
    test_log, sut_log = tmp_path / "test.log", tmp_path / "sut.log"
    if test_lines is None:
        test_lines = [
            (
                '[2025-12-22 09:00:00. <testcase classname="TestStart" '
                'testsequence="1" iteration="1"/>'
            )
        ]
    test_log.write_text("\n".join(test_lines) + "\n")
    sut_log.write_text("\n".join(sut_lines) + "\n")
    return str(test_log), str(sut_log)


def sut_block(tmp_path, start, buzzers, end):
    """Build a SUT log with a StartEvent, buzzer lines and an EndEvent."""
    lines = [
        f'[2025-12-22 {start} <testcase classname="StartEvent" whichtest="1min" elapsed="0"/>',
        *buzzers,
        f'[2025-12-22 {end} <testcase classname="EndEvent" whichtest="1min" elapsed="60"/>',
    ]
    return write_pair(tmp_path, lines)


def test_parse_log_line_valid():
    line = '[2025-12-22 10:00:00. <testcase classname="StartEvent" whichtest="1min"/>'
    ts, node = parse_log_line(line)
    assert ts == datetime(2025, 12, 22, 10, 0, 0)
    assert node.get("classname") == "StartEvent"


def test_parse_log_line_accepts_missing_and_partial_fraction():
    prefix = '[2025-12-22 10:00:00{} <testcase classname="StartEvent"/>'
    assert parse_log_line(prefix.format("."))[0] == datetime(2025, 12, 22, 10, 0, 0)
    assert parse_log_line(prefix.format(".5"))[0] == datetime(
        2025, 12, 22, 10, 0, 0, 500000
    )
    assert parse_log_line(prefix.format(".123"))[0] == datetime(
        2025, 12, 22, 10, 0, 0, 123000
    )
    assert parse_log_line(prefix.format(".123456"))[0] == datetime(
        2025, 12, 22, 10, 0, 0, 123456
    )


def test_parse_log_line_invalid():
    ts, _node = parse_log_line("junk data")
    assert ts is None


def test_parse_log_line_malformed_xml():
    ts, node = parse_log_line("[2025-12-22 10:00:00. <testcase classname=]")
    assert ts is None
    assert node is None


def test_duration_validation_failure(tmp_path):
    test_log, sut_log = write_pair(
        tmp_path,
        [
            '[2025-12-22 09:00:00. <testcase classname="StartEvent" whichtest="1min"/>',
            '[2025-12-22 09:00:10. <testcase classname="EndEvent" whichtest="1min"/>',
        ],
    )
    report = run_validation(test_log, sut_log)
    assert report["status"]["duration"] is False


def test_duration_tolerance_at_the_boundary(tmp_path):
    test_log, sut_log = sut_block(tmp_path, "09:00:00.", [], "09:01:00.250000")
    report = run_validation(test_log, sut_log)
    assert report["status"]["duration"] is True


def test_duration_tolerance_just_past_the_boundary(tmp_path):
    test_log, sut_log = sut_block(tmp_path, "09:00:00.", [], "09:01:00.250001")
    report = run_validation(test_log, sut_log)
    assert report["status"]["duration"] is False


def test_buzzer_count_mismatch(tmp_path):
    test_log, sut_log = write_pair(
        tmp_path,
        [
            '[2025-12-22 09:00:00. <testcase classname="StartEvent" whichtest="1min"/>',
            (
                '[2025-12-22 09:00:00. <testcase classname="BuzzerEvent" whichtest="1min" '
                'elapsed="0" longcount="0" shortcount="5"/>'
            ),
            '[2025-12-22 09:01:00. <testcase classname="EndEvent" whichtest="1min"/>',
        ],
    )
    report = run_validation(test_log, sut_log)
    assert report["status"]["buzzer"] is False


PASSING_PAIR = Path(__file__).resolve().parent / "data" / "passing"


def test_passing_fixture_pair_validates_end_to_end():
    """The checked-in passing pair must pass every check, not just the count (SCRUM-554)."""
    report = run_validation(
        str(PASSING_PAIR / "test.log"), str(PASSING_PAIR / "sut.log")
    )
    assert report["status"] == {
        "alignment": True,
        "count": True,
        "buzzer": True,
        "duration": True,
    }
    assert report["errors"] == []
    assert len(report["drift_records"]) == len(ONE_MIN_TABLE)


def test_full_one_minute_cycle_passes(tmp_path):
    buzzers = [
        f"[2025-12-22 09:{sec // 60:02d}:{sec % 60:02d}. "
        f'<testcase classname="BuzzerEvent" whichtest="1min" elapsed="{sec}" '
        f'longcount="{long_count}" shortcount="{short_count}"/>'
        for sec, long_count, short_count in ONE_MIN_TABLE
    ]
    test_log, sut_log = sut_block(tmp_path, "09:00:00.", buzzers, "09:01:00.")
    report = run_validation(test_log, sut_log)
    assert report["status"] == {
        "alignment": True,
        "count": True,
        "buzzer": True,
        "duration": True,
    }
    assert report["errors"] == []
    assert len(report["drift_records"]) == len(ONE_MIN_TABLE)


def test_label_alignment_mismatch(tmp_path):
    test_log, sut_log = write_pair(
        tmp_path,
        [
            '[2025-12-22 09:00:00. <testcase classname="StartEvent" whichtest="1min"/>',
            '[2025-12-22 09:00:01. <testcase classname="BuzzerEvent" whichtest="5min" elapsed="0"/>',
            '[2025-12-22 09:01:00. <testcase classname="EndEvent" whichtest="1min"/>',
        ],
    )
    report = run_validation(test_log, sut_log)
    assert report["status"]["alignment"] is False


def test_strict_exits_zero_on_the_passing_pair(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(
        "sys.argv",
        [
            "rt_data_validation.py",
            "--test",
            str(PASSING_PAIR / "test.log"),
            "--sut",
            str(PASSING_PAIR / "sut.log"),
            "--strict",
        ],
    )
    main()
    plt.close("all")


def test_strict_exits_2_on_a_failing_pair(tmp_path, monkeypatch):
    test_log, sut_log = write_pair(tmp_path, [])
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(
        "sys.argv",
        ["rt_data_validation.py", "--test", test_log, "--sut", sut_log, "--strict"],
    )
    with pytest.raises(SystemExit) as excinfo:
        main()
    assert excinfo.value.code == 2
    plt.close("all")


def test_iteration_count_mismatch(tmp_path):
    test_log, sut_log = write_pair(tmp_path, [])
    report = run_validation(test_log, sut_log)
    assert report["status"]["count"] is False
    assert any("Count mismatch" in err for err in report["errors"])


def test_line_number_accuracy(tmp_path):
    test_log, sut_log = write_pair(
        tmp_path,
        [
            "[Noise]",
            "[Noise]",
            "[Noise]",
            "[Noise]",
            "[Noise]",
            '[2025-12-22 09:00:00. <testcase classname="StartEvent" whichtest="1min"/>',
            (
                '[2025-12-22 09:00:01. <testcase classname="BuzzerEvent" whichtest="1min" '
                'elapsed="0" longcount="5" shortcount="5"/>'
            ),
            '[2025-12-22 09:01:00. <testcase classname="EndEvent" whichtest="1min"/>',
        ],
    )
    report = run_validation(test_log, sut_log)
    assert any("[Line 7]" in err for err in report["errors"])


def test_drift_calculation_accuracy(tmp_path):
    test_log, sut_log = write_pair(
        tmp_path,
        [
            '[2025-12-22 09:00:00. <testcase classname="StartEvent" whichtest="1min" elapsed="0"/>',
            (
                '[2025-12-22 09:00:00. <testcase classname="BuzzerEvent" whichtest="1min" '
                'elapsed="0" longcount="1" shortcount="0"/>'
            ),
            (
                '[2025-12-22 09:00:31.500 <testcase classname="BuzzerEvent" whichtest="1min" '
                'elapsed="30" longcount="0" shortcount="3"/>'
            ),
            '[2025-12-22 09:01:00. <testcase classname="EndEvent" whichtest="1min"/>',
        ],
    )
    report = run_validation(test_log, sut_log)
    drifts = {record["sec"]: record["drift_ms"] for record in report["drift_records"]}
    # Expected: 09:00:00 + 30s = 09:00:30. Actual: 09:00:31.500.
    assert drifts[0] == 0.0
    assert 1400 < drifts[30] < 1600


def test_csv_column_contract(tmp_path, monkeypatch, capsys):
    test_log, sut_log = write_pair(
        tmp_path,
        [
            '[2025-12-22 09:00:00. <testcase classname="StartEvent" whichtest="1min" elapsed="0"/>',
            (
                '[2025-12-22 09:00:00. <testcase classname="BuzzerEvent" whichtest="1min" '
                'elapsed="0" longcount="1" shortcount="0"/>'
            ),
            '[2025-12-22 09:01:00. <testcase classname="EndEvent" whichtest="1min"/>',
        ],
    )
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(
        "sys.argv",
        [
            "rt_data_validation.py",
            "--test",
            test_log,
            "--sut",
            sut_log,
            "--csv",
            "out.csv",
        ],
    )
    main()
    plt.close("all")
    with (tmp_path / "out.csv").open(newline="") as handle:
        reader = csv.DictReader(handle)
        rows = list(reader)
    assert reader.fieldnames == [
        "run",
        "version",
        "iteration",
        "label",
        "sec",
        "drift_ms",
    ]
    assert rows and rows[0]["run"] == "custom"
    assert rows[0]["version"] == VERSION
    assert (tmp_path / "drift_analysis.png").stat().st_size > 0
    assert f"VALIDATION REPORT (v{VERSION}): custom" in capsys.readouterr().out


def test_generate_plot_is_headless_and_writes_a_real_png(tmp_path, monkeypatch):
    monkeypatch.delenv("MPLBACKEND", raising=False)
    monkeypatch.chdir(tmp_path)
    # The module selects Agg before pyplot is imported (SCRUM-463).
    assert matplotlib.get_backend().lower() == "agg"
    generate_plot([{"drift_ms": 0.0}, {"drift_ms": 120.5}, {"drift_ms": -40.25}])
    plt.close("all")
    image = tmp_path / "drift_analysis.png"
    assert image.stat().st_size > 0
    with Image.open(image) as png:
        assert png.size[0] > 1
        assert png.size[1] > 1


def test_discover_log_pairs(tmp_path):
    (tmp_path / "TEST-2025-12-22.log").write_text("")
    (tmp_path / "SUT-2025-12-22.log").write_text("")
    (tmp_path / "TEST-orphan.log").write_text("")
    pairs = discover_log_pairs(str(tmp_path))
    assert pairs == [
        (
            "2025-12-22",
            str(tmp_path / "TEST-2025-12-22.log"),
            str(tmp_path / "SUT-2025-12-22.log"),
        )
    ]


def test_discover_log_pairs_missing_directory(tmp_path):
    assert discover_log_pairs(str(tmp_path / "absent")) == []


def test_version_file_is_the_single_source():
    expected = (Path(__file__).resolve().parents[1] / "VERSION").read_text().strip()
    assert VERSION == expected


def test_print_stats_without_records(capsys):
    assert print_stats([]) is None
    assert capsys.readouterr().out == ""


def test_print_stats_with_one_record(capsys):
    print_stats([{"drift_ms": 12.5}])
    out = capsys.readouterr().out
    assert "Mean (Average) :   12.500 ms" in out
    assert "Std Deviation  :      n/a ms" in out


def test_main_without_pairs_exits(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(
        "sys.argv", ["rt_data_validation.py", "--dir", str(tmp_path / "absent")]
    )
    with pytest.raises(SystemExit) as excinfo:
        main()
    assert excinfo.value.code == 1
    assert "No log pairs found" in capsys.readouterr().out


def test_main_processes_a_directory_of_pairs(tmp_path, monkeypatch):
    sut_lines = (
        '[2025-12-22 09:00:00. <testcase classname="StartEvent" whichtest="1min" elapsed="0"/>\n'
        '[2025-12-22 09:00:30. <testcase classname="BuzzerEvent" whichtest="1min" '
        'elapsed="30" longcount="0" shortcount="3"/>\n'
        '[2025-12-22 09:01:00. <testcase classname="EndEvent" whichtest="1min"/>\n'
    )
    test_lines = '[2025-12-22 09:00:00. <testcase classname="TestStart" testsequence="1" iteration="1"/>\n'
    logs = tmp_path / "logs"
    logs.mkdir()
    for stamp in ("2025-12-22", "2025-12-23"):
        (logs / f"TEST-{stamp}.log").write_text(test_lines)
        (logs / f"SUT-{stamp}.log").write_text(sut_lines)
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr("sys.argv", ["rt_data_validation.py", "--dir", str(logs)])
    main()
    plt.close("all")
    with (tmp_path / "drift_results.csv").open(newline="") as handle:
        runs = {row["run"] for row in csv.DictReader(handle)}
    assert runs == {"2025-12-22", "2025-12-23"}
