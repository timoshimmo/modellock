"""R6 review verifies local evidence without promoting applications or release state."""

import csv
import json
from pathlib import Path
import re
from unittest.mock import patch
from harness.r5.vm.run import expected, trial
from harness.r6.revit.preflight import ROUTES, rights

HERE = Path(__file__).resolve().parent
DOCS = HERE.parents[1] / "docs"


def read(path):
    return json.loads((HERE / path).read_text())


def check():
    report = (DOCS / "stage-0/remediation-r6.md").read_text()
    rows = re.findall(r"^\| (\d\d) \| ([A-Z ]+) \|", report, re.M)
    assert rows == [
        (f"{i:02}", "PASS" if i in (1, 5, 6, 7, 8) else "FAIL") for i in range(1, 15)
    ]
    assert "HOLD Stage 1" in report
    with (DOCS / "stage-0/coverage.csv").open(newline="") as stream:
        pairs = {(r["requirement"], r["test"]) for r in csv.DictReader(stream)}
    refs = re.findall(r"([A-Z]+-FR-\d{3}) / ([A-Z]+-QA-\d{3})", report)
    assert len(refs) >= 5 and set(refs) <= pairs
    with (HERE / "vendor/sources.csv").open(newline="") as stream:
        sources = list(csv.DictReader(stream))
    assert [s["reference"] for s in sources] == list("ABCDE")
    assert all(
        re.fullmatch("[0-9a-f]{64}", s["sha256"]) and int(s["response_bytes"]) > 0
        for s in sources
    )
    assert sources[-1]["origin"] == "Third-party documentation mirror"
    r = read("revit/evidence.json")
    o = read("oracle/evidence.json")
    assert r["operator_record"] == "NOT_SUPPLIED" and r["external_dispatch"] is False
    assert len(r["requests"]) == 4 and o["requests"] == dict.fromkeys(
        r["requests"], "NOT_RUN"
    )
    for route, item in zip(ROUTES, r["routes"], strict=True):
        assert item["route"] == route and item["execution"] == "NOT_RUN"
        assert item["metadata"] == item["intake"] == "BLOCKED" and item["issues"]
        assert read("revit/" + route + "-review.json") == rights(route)
    assert len(o["synthetic"]) == 12 and all(
        set(v.values()) == {"EXACT_CONTROL"} for v in o["synthetic"].values()
    )
    assert len(o["diagnostics"]) == 14
    for label, n in [("CHANGED", 10), ("BLOCKED", 4)]:
        assert sum(label in v.values() for v in o["diagnostics"].values()) == n
    f = read("fence/evidence.json")
    assert f["delivery"] == o["delivery"] == "BLOCKED"
    for op in ("inspect", "record"):
        for case in ("pre-ack", "post-ack", "partition", "offline"):
            assert f["cases"][op + "-" + case] == "BLOCKED"
        assert f["cases"][op + "-restart"]["revoked"] == 1
    prior = read("../r5/vm/evidence.json")
    vm = read("vm.json")
    assert vm["independent"] is False and vm["host"] == "local TCG"
    assert vm["sha256"] == read("../r3/vm/evidence.json")["sha256"] | prior["sha256"]
    with patch.object(trial, "expected", expected):
        for a, b in zip(prior["runs"], vm["runs"], strict=True):
            assert a["kind"] == b["kind"] and 0 < b["end"] - b["begin"] < 300
            result = trial.validate(b["kind"], b["serial"].encode())
            assert all(a[k] == b[k] == v for k, v in result.items())
    print(
        "R6 local checks consistent. Programme A blocked. Revit NOT_RUN. Stage 1 HOLD."
    )


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    check()
