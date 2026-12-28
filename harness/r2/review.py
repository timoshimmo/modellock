"""Consistency checks for R2 observations and the repeat decision only."""

import csv
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
DOCS = HERE.parents[1] / "docs"


def table(path):
    with path.open(newline="") as f:
        return list(csv.DictReader(f))


def review():
    text = (DOCS / "stage-0/remediation-r2.md").read_text()
    rows = re.findall(r"^\| (\d\d) \| (PASS|FAIL|CONDITIONAL PASS) \|", text, re.M)
    assert [k for k, v in rows] == [f"{i:02d}" for i in range(1, 15)]
    assert {k for k, v in rows if v == "PASS"} == {"01", "05", "06", "07", "08"}
    assert sum(v == "FAIL" for k, v in rows) == 9 and "HOLD" in text
    links = {
        (r["Requirement ID"], r["Test ID"])
        for r in table(DOCS / "requirements/requirement-test-links.csv")
    }
    traces = table(HERE / "trace.csv")
    assert len(traces) == len({(r["file"], r["selector"]) for r in traces}) == 14
    for row in traces:
        assert (row["requirement"], row["test"]) in links
        assert dict(rows)[row["criterion"]] == "FAIL"
        item = json.loads((HERE / row["file"]).read_bytes())
        for key in row["selector"].split("/"):
            item = item[key]
        assert str(item) == row["expected"], row
    trials = json.loads((HERE / "authority/evidence.json").read_bytes())["trials"]
    assert len(trials) == 17 and all(
        t["delivery"] == "BLOCKED" for t in trials.values()
    )
    blockers = table(DOCS / "governance/blocker-register.csv")
    critical = [r for r in blockers if r["Severity"] == "Critical"]
    assert len(critical) == 6 and all(
        r["Status"] == "PARTIALLY RESOLVED" for r in critical
    )
    print("14 scoped observations and 14 review rows checked. Stage 1 HOLD.")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Assertions required")
    review()
