"""The pages must stay true: links resolve, pages stay short, tables match (SCRUM-552).

Each page the repository keeps by hand is checked against the code it describes, so
a stale table or a dead link fails the gate instead of surviving until a review.
"""

import re
from pathlib import Path

from rt_data_validation import EXPECTED_ACTIVATIONS

ROOT = Path(__file__).resolve().parent.parent
PAGES = [
    ROOT / "README.md",
    ROOT / "CONTRIBUTING.md",
    ROOT / "references.md",
    ROOT / "rt_data_validation_spec.md",
    ROOT / "walkthrough.md",
    *sorted((ROOT / "docs").rglob("*.md")),
]
LINK = re.compile(r"\[[^\]]*\]\(([^)\s]+)")
ROW = re.compile(r"^\|\s*(\d+)\s*\|\s*(\d+)\s*\|\s*(\d+)\s*\|$", re.MULTILINE)
MAX_LINES = 200
# The spec page mirrors the delivered specification; it is not ours to cut, so it is
# checked for links and tables but not for length.
SIZE_EXEMPT = {ROOT / "rt_data_validation_spec.md"}


def test_every_relative_link_resolves():
    missing = []
    for page in PAGES:
        for target in LINK.findall(page.read_text()):
            if target.startswith(("http://", "https://", "mailto:", "#")):
                continue
            path = page.parent / target.split("#", 1)[0]
            if not path.exists():
                missing.append(f"{page.relative_to(ROOT)} -> {target}")
    assert not missing, "dead relative links: " + ", ".join(missing)


def test_pages_stay_short():
    long_pages = [
        f"{page.relative_to(ROOT)} ({len(page.read_text().splitlines())})"
        for page in PAGES
        if page not in SIZE_EXEMPT and len(page.read_text().splitlines()) > MAX_LINES
    ]
    assert not long_pages, f"pages over {MAX_LINES} lines: " + ", ".join(long_pages)


def test_activation_tables_match_the_code():
    text = (ROOT / "docs/product-requirements.md").read_text()
    activation = re.search(
        r"^## Buzzer activation$\n(.*?)(?=^## |\Z)", text, re.MULTILINE | re.DOTALL
    )
    assert activation, "docs/product-requirements.md lost the Buzzer activation section"
    tables = {}
    for label in EXPECTED_ACTIVATIONS:
        section = re.search(
            rf"^### {label}$\n(.*?)(?=^### |\Z)",
            activation.group(1),
            re.MULTILINE | re.DOTALL,
        )
        assert section, f"docs/product-requirements.md lost the {label} table"
        tables[label] = {
            int(seconds): (int(long), int(short))
            for seconds, long, short in ROW.findall(section.group(1))
        }
    assert tables == EXPECTED_ACTIVATIONS


def test_readme_links_the_references_page():
    assert "[references.md](references.md)" in (ROOT / "README.md").read_text()


def test_readme_states_the_measured_coverage_floor():
    floor = re.search(
        r"^fail_under = (\d+)$",
        (ROOT / ".coveragerc").read_text(),
        re.MULTILINE,
    )
    stated = re.search(
        r"# the (\d+) floor lives in \.coveragerc",
        (ROOT / "README.md").read_text(),
    )
    assert stated, "README must name the coverage floor and where it lives"
    assert int(stated.group(1)) == int(floor.group(1))
