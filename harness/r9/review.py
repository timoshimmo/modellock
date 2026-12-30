"""Reconcile R9 observations with the exit matrix and frozen trace pairs."""

import csv
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def read(name):
    return json.loads((HERE / name).read_bytes())


def check():
    reports = {
        k: read(k + "/evidence.json") for k in ("live", "light", "detail", "camera")
    }
    assert all(r["delivery"] == "BLOCKED" for r in reports.values())
    assert reports["detail"]["approval"] == "PENDING"
    profiles = read("../r8/quality/evidence.json")["profiles"]
    for suite in ("live", "light", "detail"):
        assert set(reports[suite]["engines"]) == {"cycles", "mitsuba"}
    for engine, live in reports["live"]["engines"].items():
        base = profiles[engine + "-24"]
        assert live["rgb16"] == base["rgb16"]
        assert (
            live["capture"]
            == base["capture"]
            == read("detail/" + engine + ".json")["capture"]
        )
        assert (
            reports["light"]["engines"][engine]["version"] == base["capture"]["version"]
        )
        assert set(reports["detail"]["engines"][engine]["rgb16"]).isdisjoint(
            base["rgb16"]
        )
    for variant in ("relative", "embedded"):
        assert reports["camera"][variant]["camera"] == "DRIFT"
    docs = ROOT / "docs/stage-0"
    text = (docs / "remediation-r9.md").read_text()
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
        "R9 local controls matched. Revit NOT_RUN. Five bounded passes, nine failures. Stage 1 HOLD."
    )


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    check()
