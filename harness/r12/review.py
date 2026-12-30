"""Reconcile R12 observations with the exit matrix and frozen trace pairs."""

import csv
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def read(name):
    return json.loads((HERE / name).read_bytes())


def check():
    full, region, repeat, geometry, colour = [
        read(k + "/evidence.json")
        for k in ("full", "region", "region/repeat", "geometry", "colour")
    ]
    assert all(
        r["delivery"] == "BLOCKED" for r in (full, region, repeat, geometry, colour)
    )
    assert full["approval"] == "PENDING"
    assert region["bounds"] == [870, 270, 180, 135] and repeat["seed"] == 813
    assert set(full["engines"]) == {"cycles", "mitsuba"}
    for engine, row in full["engines"].items():
        fmt = row["format"]
        assert fmt["engine"] == engine and fmt["delivery"] == "BLOCKED"
        assert (fmt["width"], fmt["height"], fmt["spp"]) == (1920, 1080, 8)
        assert row["measures"]["region_rgb16"] == region["engines"][engine]["rgb16"]
        assert repeat["engines"][engine]["rgb16"] != row["measures"]["region_rgb16"]
    assert set(geometry["witnesses"]) == {"control", "shift", "crop"}
    for case in geometry["witnesses"].values():
        for phase in ("imported", "staged"):
            for method in ("settings", "matrix"):
                sides = case[phase][method]
                assert set(sides) == {"left", "right", "top", "bottom", "near", "far"}
                assert all(
                    p["source_inside"] != p["other_inside"] for p in sides.values()
                )
    docs = ROOT / "docs/stage-0"
    text = (docs / "remediation-r12.md").read_text()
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
        "R12 local controls matched. Revit NOT_RUN. Five bounded passes, nine failures. Stage 1 HOLD."
    )


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    check()
