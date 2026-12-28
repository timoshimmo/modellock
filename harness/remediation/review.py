"""Validate the R1 review at this revision, without granting sign-off."""

import csv
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
STAGE = ROOT / "docs/stage-0"


def load(name):
    return json.loads((HERE / name / "evidence.json").read_text())


def check():
    review = (STAGE / "remediation.md").read_text()
    rows = re.findall(r"^\| (\d\d) \| (PASS|FAIL|CONDITIONAL PASS) \|", review, re.M)
    assert [k for k, v in rows] == [f"{i:02d}" for i in range(1, 15)]
    assert {k for k, v in rows if v == "PASS"} == {"01", "05", "06", "07", "08"}
    assert sum(v == "FAIL" for k, v in rows) == 9 and "HOLD" in review
    assert load("camera")["camera"]["defaultMatchesAuthored"] is False
    assert load("isolation")["filesystem"]["status"] == "FAIL"
    ifc = load("ifc")
    assert ifc["freshManifestMatchesArchived"] and len(ifc["inventory"]) == 6
    assert len(ifc["challenges"]) == 5
    assert all(c["expected"] == c["observed"] for c in ifc["challenges"].values())
    routes = load("precision")["routes"].values()
    cases = [r for route in routes for r in route["rows"]]
    probes = [r for route in routes for r in route["probes"]]
    assert len(cases) == 38 and len(probes) == 41
    assert all(
        r["expected"] == r["report"]["comparison"]
        and r["report"]["delivery"] == "BLOCKED"
        for r in cases
    )
    assert all(p["actual"] == p["expected"] for p in probes)
    assert sum(p["actual"] == "CHANGED" and p["old"] == "SAME" for p in probes) == 15
    for name, field in [
        ("requirements-traceability", "Requirement ID"),
        ("test-inventory", "Test ID"),
    ]:
        with (ROOT / f"docs/requirements/{name}.csv").open(newline="") as f:
            ids = {row[field] for row in csv.DictReader(f)}
        pattern = r"\b[A-Z]+-" + ("QA" if field == "Test ID" else "FR") + r"-\d{3}\b"
        anchors = set(re.findall(pattern, review))
        assert anchors and not anchors - ids, anchors - ids
    print("R1 review consistent. Stage 1 HOLD.")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run with assertions enabled")
    check()
