"""Check R5 dispositions against retained evidence without issuing approvals."""

from collections import Counter
import csv
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
DOC = HERE.parents[1] / "docs"


def rows(name):
    with (HERE / "external" / (name + ".csv")).open(newline="") as f:
        return list(csv.DictReader(f))


def evidence(name):
    return json.loads((HERE / name / "evidence.json").read_text())


def review():
    report = (DOC / "stage-0/remediation-r5.md").read_text()
    decisions = re.findall(r"^\| (\d\d) \| ([A-Z ]+) \|", report, re.M)
    assert decisions == [
        (f"{i:02}", "PASS" if i in (1, 5, 6, 7, 8) else "FAIL") for i in range(1, 15)
    ]
    assert "HOLD Stage 1" in report
    trace = rows("trace")
    assert Counter(r["scope"] for r in trace) == {"PARTIAL": 7, "CONTEXT_ONLY": 164}
    assert all(r["independent_review"] == "PENDING" for r in trace)
    anchors = re.findall(r"([A-Z]+-FR-\d{3}) / ([A-Z]+-QA-\d{3})", report)
    assert len(anchors) == 5 and set(anchors) <= {
        (r["requirement"], r["test"]) for r in trace if r["scope"] == "PARTIAL"
    }
    queue = rows("decisions")
    assert len(queue) == 182 and all(
        r["review"] == "PENDING"
        and r["owner"]
        and r["approvers"]
        and not r["signature_ref"]
        for r in queue
    )
    assert {r["id"] for r in queue if r["id"].startswith("AUD-C-")} == {
        f"AUD-C-0{i}" for i in range(1, 7)
    }
    schedule = rows("schedule")
    assert len(schedule) == 176 and all(r["state"] == "NOT_RUN" for r in schedule)
    g = evidence("geometry")
    assert g["raw_R4"] == dict(geometry="CHANGED", camera="BLOCKED")
    assert g["scores"] == dict(
        geometry=dict(TP=18, TN=45, withheld=9), camera=dict(TP=27, TN=36, withheld=9)
    )
    a = evidence("appearance")
    assert (
        a["inputs"] == g["fixture"]
        and a["approval"] == "PENDING"
        and a["delivery"] == g["delivery"] == "BLOCKED"
    )
    assert {k: v["coatChangedPixels"] for k, v in a["engines"].items()} == dict(
        cycles=22727, mitsuba=22311
    )
    pub = evidence("publication")["cases"]
    proof = evidence("custody")
    assert (
        proof["external_delivery"]
        == pub["inconclusive"]
        == pub["delayed-after-revoke"]
        == "BLOCKED"
    )
    assert proof["review"] == "PENDING" and proof["cases"] == {
        k: pub[k] for k in ("private-control", "delayed-after-revoke")
    }
    print("R5 review consistent. Five bounded passes, nine failures. Stage 1 HOLD.")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    review()
