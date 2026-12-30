"""Reconcile R8 observations with the exit matrix and frozen trace pairs."""

import csv
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def read(name):
    return json.loads((HERE / name).read_bytes())


def check():
    profiles = read("quality/evidence.json")["profiles"]
    materials = read("materials/evidence.json")
    assert len(profiles) == 4
    for engine, row in materials["engines"].items():
        base = profiles[engine + "-24"]
        assert row["version"] == base["capture"]["version"]
        assert materials["job"] == base["job"]
        assert (
            base["rgb16"]
            == read("../r7/render/evidence.json")["engines"][engine]["rgb16"]
        )
    vm = read("vm.json")
    prior = read("../r7/vm.json")
    assert vm["sha256"] == prior["sha256"] and vm["independent"] is False
    for old, new in zip(prior["runs"], vm["runs"], strict=True):
        for k in ("kind", "digest", "checks", "delivery", "uid"):
            assert old[k] == new[k]
        assert 0 < new["end"] - new["begin"] < 300
    docs = ROOT / "docs/stage-0"
    text = (docs / "remediation-r8.md").read_text()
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
        "R8 local controls matched. Revit NOT_RUN. Five bounded passes, nine failures. Stage 1 HOLD."
    )


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    check()
