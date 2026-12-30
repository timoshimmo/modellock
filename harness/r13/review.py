"""Reconcile R13 observations with the exit matrix and frozen trace pairs."""

import csv
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def read(name):
    return json.loads((HERE / name).read_bytes())


def check():
    from harness.r13.native.run import tile, probe_job, key, base, COUNT
    from harness.r13.controls.run import OFFSETS, request

    native, controls, lineage = [
        read(k + "/evidence.json") for k in ("native", "controls", "lineage")
    ]
    assert all(r["delivery"] == "BLOCKED" for r in (native, controls, lineage))
    assert native["approval"] == lineage["approval"] == "PENDING"
    fmt = native["format"]
    assert (
        fmt["engine"],
        fmt["delivery"],
        fmt["width"],
        fmt["height"],
        fmt["spp"],
    ) == ("mitsuba", "BLOCKED", 1920, 1080, 128)
    assert native["oidn"] == lineage["oidn"]
    assert controls["seed"] == 913
    usage = read("native/usage.json")
    assert len(native["tiles"]) == len(usage["tiles"]) == COUNT == 24
    assert len({row["rgb16"] for row in native["tiles"]}) == COUNT
    for i, row in enumerate(native["tiles"]):
        data = tile(i)
        u = usage["tiles"][i]
        assert row["job"] == key(data) == u["job"]
        assert row["region"] == data["region"] and [row["seed"]] == data["seeds"]
        assert row["capture"] == u["receipt"]["capture.json"]
        assert 0 < u["seconds"] < 540 and u["peak_rss_kib"] > 0
    assert len(controls["regions"]) == len(native["probes"]) == 3
    assert len(native["scores"]) == 7
    for i, (x, y) in enumerate(OFFSETS):
        name = f"{x}-{y}"
        assert controls["regions"][name]["job"] == key(request(x, y))
        assert native["probes"][name]["job"] == key(probe_job(i))
        for suite, rows in (
            ("native", native["probes"]),
            ("controls", controls["regions"]),
        ):
            assert rows[name]["rgb16"] == base.digest(
                (HERE / suite / (name + ".rgb16")).read_bytes()
            )
    repeat = read("../r12/region/repeat/evidence.json")["engines"]["mitsuba"]["scores"]
    for k, v in repeat.items():
        assert native["scores"]["mitsuba"][k + "8"] == v
    docs = ROOT / "docs/stage-0"
    text = (docs / "remediation-r13.md").read_text()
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
        "R13 local controls matched. Revit NOT_RUN. Five bounded passes, nine failures. Stage 1 HOLD."
    )


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    check()
