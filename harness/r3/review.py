"""Check R3 evidence consistency. This does not grant release authority."""

import csv
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
DOCS = HERE.parents[1] / "docs"


def review():
    matrix = (DOCS / "stage-0/remediation-r3.md").read_text()
    decisions = re.findall(
        r"^\| (\d\d) \| (PASS|FAIL|CONDITIONAL PASS) \|", matrix, re.M
    )
    assert [i for i, _ in decisions] == [f"{i:02d}" for i in range(1, 15)]
    assert {i for i, status in decisions if status == "PASS"} == {
        "01",
        "05",
        "06",
        "07",
        "08",
    }
    assert sum(status == "FAIL" for _, status in decisions) == 9 and "HOLD" in matrix
    with (DOCS / "requirements/requirement-test-links.csv").open(newline="") as f:
        pairs = {(r["Requirement ID"], r["Test ID"]) for r in csv.DictReader(f)}
    anchors = re.findall(r"([A-Z]+-FR-\d{3}) / ([A-Z]+-QA-\d{3})", matrix)
    assert len(anchors) >= 3 and set(anchors) <= pairs
    cleanup = json.loads((HERE / "vm/cleanup.json").read_text())
    assert cleanup == dict(
        controllerExit=73,
        guest="ifc",
        phase="boot",
        pidfdExitWithinSeconds=5,
        reaped=True,
        delivery="BLOCKED",
    )
    assert (
        len(json.loads((HERE / "publication/evidence.json").read_text())["trials"])
        == 12
    )
    scores = json.loads((HERE / "geometry/evidence.json").read_text())["scores"]
    assert scores == {
        "camera": {"TN": 18, "TP": 6},
        "geometry": {"TN": 18, "TP": 12, "blocked": 6},
    }
    print("R3 evidence checked. Independent validation pending. Stage 1 HOLD.")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    review()
