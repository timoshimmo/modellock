"""Reconcile the R1 decision, archived receipts and earlier gate evidence."""

import csv
from hashlib import sha256
from copy import deepcopy
import json
from pathlib import Path
import re

from PIL import Image
from prototype import jobs, provenance
from harness.stage1.exit import check as previous
from harness.stage1.exit.lineage import WORKERS, digest, file_hash

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
RUN = HERE / "run"
REVIEW = ROOT / "docs/stage-1/remediation-r1.md"


def receipts():
    history = json.loads((RUN / "history.json").read_bytes())
    (upload,) = [e for e in history if e["action"] == "upload" and "baseline" in e]
    baseline = file_hash(RUN / "baseline.json")
    assert baseline == upload["baseline"]
    workers = {**WORKERS, "inventory": "inventory.py", "provenance": "provenance.py"}
    turns = []
    outputs = []
    for event in history:
        if event["action"] == "propose":
            turns.append(digest(event))
        elif event["action"] == "approve":
            receipt = event
        elif event["action"] == "render":
            report = event["report"]
            proof = report["lineage"]
            assert proof["workers"] == {
                name: file_hash(ROOT / "prototype" / path)
                for name, path in workers.items()
            }
            assert proof["approvalId"] == digest(receipt)
            assert proof["turn"] == turns[-1] and proof["conversation"] == turns
            assert (
                proof["importRun"]
                == upload["importRun"]
                == digest(["import/1", proof["project"], baseline])
            )
            assert proof["audit"] == file_hash(RUN / "audit.json")
            assert proof["facts"] == file_hash(RUN / "facts.json")
            assert proof["missing"] == [] and proof["delivery"] == "BLOCKED"
            assert report["id"] == digest(
                {k: v for k, v in report.items() if k != "id"}
            )
            assert report["job"]["diagnostics"]["image"]["status"] == "PASS"
            assert [e["seq"] for e in report["job"]["events"]] == [1, 2, 3, 4, 5]
            for section, key in (
                ("operation", "id"),
                ("approval", "id"),
                ("view", "camera"),
                ("workers", "renderer"),
                ("workers", "verifier"),
                ("workers", "importer"),
            ):
                broken = deepcopy(report)
                del broken["lineage"][section][key]
                try:
                    provenance.require_links(broken)
                except jobs.Denied as exc:
                    assert str(exc) == f"INCOMPLETE_LINEAGE:{section}.{key}"
                else:
                    raise AssertionError("Missing reference went unreported")
            outputs.append(report["id"])
    assert len(outputs) == len(set(outputs)) == 2
    for name in ("still.png", "detail-still.png"):
        with (
            Image.open(RUN / name) as current,
            Image.open(HERE.parent / "exit/run" / name) as control,
        ):
            assert (
                current.mode == control.mode == "RGB" and current.size == control.size
            )
            assert current.tobytes() == control.tobytes()
            print(
                name,
                "decoded RGB matched Prompt 14",
                sha256(current.tobytes()).hexdigest(),
            )
    print(
        "Both report IDs, approval and turn links, import evidence and eleven script identities matched"
    )


def review():
    text = REVIEW.read_text()
    assert "Stage 2 entry — FAIL" in text
    rows = [
        line.strip("|").split("|")
        for line in text.splitlines()
        if re.match(r"^\| \d\d · ", line)
    ]
    assert [r[0].split()[0] for r in rows] == [f"{i:02}" for i in range(1, 14)]
    with (ROOT / "docs/requirements/requirement-test-links.csv").open(newline="") as f:
        links = {(r["Requirement ID"], r["Test ID"]) for r in csv.DictReader(f)}
    actual = set()
    for row in rows:
        assert len(row) == 7 and all(cell.strip() for cell in row)
        assert row[1].strip() in (
            "PASS",
            "PASS_WITH_WARNINGS",
            "BLOCKED",
            "FAIL",
            "NOT_RUN",
        )
        assert "](" in row[4]
        pairs = re.findall(r"([A-Z]+-FR-\d+) ([A-Z]+-QA-\d+)", row[3])
        assert pairs and set(pairs) <= links
        actual.update(pairs)
    statuses = [r[1].strip() for r in rows]
    assert statuses.count("PASS") == 5 and statuses.count("PASS_WITH_WARNINGS") == 8
    assert all(statuses[i - 1].startswith("PASS") for i in (5, 6, 11, 12, 13))
    expected = set(
        re.findall(r"([A-Z]+-FR-\d+) ([A-Z]+-QA-\d+)", previous.REVIEW.read_text())
    )
    assert actual >= expected and len(expected) == 26
    for page in [REVIEW, ROOT / "harness/code_review/stage-1-r1.md"]:
        for link in re.findall(r"\]\(([^)]+)\)", page.read_text()):
            assert (page.parent / link).is_file(), link
    print(
        "R1: 13 criteria and", len(actual), "source pairs. Stage 2 recommendation FAIL."
    )


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("enable assertions")
    previous.main()
    receipts()
    review()
