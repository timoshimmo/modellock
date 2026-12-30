"""Reconcile R10 observations with the exit matrix and frozen trace pairs."""

import csv
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def read(name):
    return json.loads((HERE / name).read_bytes())


def check():
    camera, glass, publication, views = [
        read(k + "/evidence.json") for k in ("camera", "glass", "publication", "views")
    ]
    assert all(r["delivery"] == "BLOCKED" for r in (camera, glass, publication, views))
    assert views["approval"] == "PENDING"
    assert len(publication["cases"]) == 6 and set(publication["acknowledged"]) == {
        "before",
        "after",
    }
    for row in publication["acknowledged"].values():
        assert row["reopened"]["inspection"] == "BLOCKED"
        assert row["final"]["state"] == "REVOKED"
    assert set(camera["measurements"]) == {"control", "shift", "crop"}
    for case in camera["cases"].values():
        assert case["imported"]["active"] is None
    assert set(glass["engines"]) == {"cycles", "mitsuba"}
    assert set(views["views"]) == {"FX01", "FX02", "FX03", "FX04A", "FX04B", "omitted"}
    for engine in glass["engines"]:
        first, second = [
            views["views"][v][engine]["capture"] for v in ("FX04A", "FX04B")
        ]
        assert (
            first["world"] != second["world"] and first["objects"] == second["objects"]
        )
    docs = ROOT / "docs/stage-0"
    text = (docs / "remediation-r10.md").read_text()
    rows = re.findall(r"^\| (\d\d) \| ([A-Z ]+) \|", text, re.M)
    assert rows == [
        (f"{i:02}", "PASS" if i in (1, 5, 6, 7, 8) else "FAIL") for i in range(1, 15)
    ]
    assert "HOLD Stage 1" in text
    with (docs / "coverage.csv").open(newline="") as stream:
        pairs = {(r["requirement"], r["test"]) for r in csv.DictReader(stream)}
    refs = re.findall(r"([A-Z]+-FR-\d{3}) / ([A-Z]+-QA-\d{3})", text)
    assert len(refs) >= 5 and set(refs) <= pairs
    for url in re.findall(r"\]\(([^)]+)\)", text):
        assert (docs / url).is_file(), url
    print(
        "R10 local controls matched. Revit NOT_RUN. Five bounded passes, nine failures. Stage 1 HOLD."
    )


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    check()
