"""Validate the frozen Prompt 14 review and trace links, without granting a gate."""

from collections import Counter
import csv
from hashlib import sha256
from PIL import Image
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[3]
REVIEW = ROOT / "docs/stage-1/exit-review.md"
LOG = Path(__file__).with_name("validation.txt")


def records(name):
    with (ROOT / name).open(newline="") as f:
        return list(csv.DictReader(f))


def main():
    text = REVIEW.read_text()
    log = LOG.read_text()
    revision = "5c93cb257945e5aa14f9e8059d28c412da805997"
    assert revision in text and revision in log
    assert "Stage 2 entry — FAIL. Human decision pending." in text
    rows = [
        s.strip("|").split("|")
        for s in text.splitlines()
        if re.match(r"^\| \d\d · ", s)
    ]
    assert [r[0].split()[0] for r in rows] == [f"{n:02}" for n in range(1, 14)]
    assert Counter(r[1].strip() for r in rows) == {
        "PASS": 4,
        "PASS_WITH_WARNINGS": 4,
        "FAIL": 5,
    }
    assert [r[0].split()[0] for r in rows if r[1].strip() == "FAIL"] == [
        "05",
        "06",
        "11",
        "12",
        "13",
    ]
    requirements = {
        r["Requirement ID"]: r
        for r in records("docs/requirements/requirements-traceability.csv")
    }
    tests = {r["Test ID"] for r in records("docs/requirements/test-inventory.csv")}
    links = {
        (r["Requirement ID"], r["Test ID"])
        for r in records("docs/requirements/requirement-test-links.csv")
    }
    for block, indices in (
        (56, [2]),
        (101, range(1, 6)),
        (115, range(1, 4)),
        (181, range(1, 8)),
    ):
        for index in indices:
            master = requirements[f"LOCAL-M-B{block:03}R{index:02}"]
            assert master["PRD"] == "MODELLOCK-MPRD-001" and master["Version"] == "1.3"
    pairs = set()
    for row in rows:
        assert len(row) == 7 and all(x.strip() for x in row) and "](" in row[4]
        assert row[2].strip() in ("Low", "Medium", "High", "Critical")
        sources = re.findall(r"([A-Z]+-FR-\d{3}) ([A-Z]+-QA-\d{3})", row[3])
        assert sources and len(sources) == row[3].count("-FR-") == row[3].count("-QA-")
        for req, test in sources:
            assert test in requirements[req]["QA test ID"].split("; ") and test in tests
            assert (req, test) in links
            pairs.add((req, test))
        for test in re.findall(r"test_\w+", re.sub(r"\]\([^)]+\)", "]", row[4])):
            assert test + " (" in log, test
    assert len(pairs) == 26
    for page in [REVIEW, ROOT / "harness/code_review/prompt-14.md", ROOT / "PLANS.md"]:
        for path in re.findall(r"\]\(([^)]+)\)", page.read_text()):
            assert (page.parent / path).is_file(), path
    blockers = records("docs/governance/blocker-register.csv")
    critical = {r["Blocker ID"]: r for r in blockers if r["Severity"] == "Critical"}
    assert len(critical) == 6 and set(critical) == set(
        re.findall(r"^\| (AUD-C-\d+) ", text, re.M)
    )
    assert all(
        r["Status"] == "PARTIALLY RESOLVED" and not r["Waiver expiry"]
        for r in critical.values()
    )
    queue = records("harness/r5/external/decisions.csv")
    assert len(queue) == 182 and {r["id"] for r in queue} >= set(critical)
    assert all(not r["signature_ref"] for r in queue)
    routes = records("harness/r4/routes.csv")
    assert len({r["application"] for r in routes}) == 9 and all(
        r["registry"] == "Not Validated" for r in routes
    )
    assert Counter(r["R4 execution"] for r in routes) == {
        "NOT_RUN": 16,
        "PARTIAL_CONTROLS": 2,
    }
    assert re.findall(r"^Ran (\d+) tests? in ", log, re.M) == [
        "42",
        "4",
        "10",
        "5",
        "14",
        "26",
        "16",
        "3",
        "1",
    ]
    assert (
        log.count("decoded RGB matched") == 2
        and log.count("Appearance QA gap reproduced") == 2
    )
    for name in ("still.png", "detail-still.png"):
        with (
            Image.open(LOG.parent / "run" / name) as new,
            Image.open(ROOT / "harness/stage1/stills/evidence" / name) as control,
        ):
            assert new.size == control.size and new.mode == control.mode == "RGB"
            assert new.tobytes() == control.tobytes()
            assert (
                f"{name} decoded RGB matched {sha256(new.tobytes()).hexdigest()}" in log
            )
    assert log.count("rejected CLOCK_DRIFT") == 3 and log.count("withheld preview") == 2
    assert "Recovered queued job, completed attempt 2 once" in log
    print(
        "13 criteria, 26 source pairs, 6 Critical items, 18 route records and review evidence reconciled. Stage 2 recommendation FAIL."
    )


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("enable assertions")
    main()
