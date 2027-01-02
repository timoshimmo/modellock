"""Reconcile Prompt 14 R2 against source IDs, independent controls and real returns."""

from hashlib import sha256
import csv
import json
from pathlib import Path
import re

from PIL import Image

from harness.stage1.exit import check as original
from harness.stage1.exit.lineage import WORKERS, file_hash, digest
from prototype.render.verify import raster_map

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
RUN = HERE / "run"
REVIEW = ROOT / "docs/stage-1/remediation-r2.md"


def receipts(run=RUN):
    history = json.loads((run / "history.json").read_bytes())
    workers = {**WORKERS, "inventory": "inventory.py", "provenance": "provenance.py"}
    scripts = {k: file_hash(ROOT / "prototype" / v) for k, v in workers.items()}
    baseline = file_hash(run / "baseline.json")
    turns = []
    reports = []
    for event in history:
        if event["action"] == "propose":
            turns.append(digest(event))
        elif event["action"] == "approve":
            approval = event
        elif event["action"] == "render":
            report = event["report"]
            path = report["lineage"]
            assert path["schema"] == "local-report/4" and path["workers"] == scripts
            assert path["conversation"] == turns and path["turn"] == turns[-1]
            assert path["approvalId"] == digest(approval)
            assert path["operation"]["id"] == approval["id"]
            assert path["baseline"] == baseline
            assert path["importRun"] == digest(["import/1", path["project"], baseline])
            for field in ("audit", "facts", "manifest"):
                assert path[field] == file_hash(run / (field + ".json"))
            assert path["missing"] == [] and path["delivery"] == "BLOCKED"
            assert digest(path) == report["job"]["binding"]
            assert report["id"] == digest(
                {k: v for k, v in report.items() if k != "id"}
            )
            prefix = "detail-" if reports else ""
            assert json.loads((run / (prefix + "report.json")).read_bytes()) == report
            assert report["capture"] == file_hash(run / (prefix + "capture.json"))
            still = run / (prefix + "still.png")
            assert report["png"] == file_hash(still)
            with Image.open(still) as image:
                expected = raster_map()[path["profile"]][path["operation"]["color"]]
                assert (
                    image.mode == "RGB"
                    and expected
                    == path["expectedRGB"]
                    == sha256(image.tobytes()).hexdigest()
                )
            reports.append(report["id"])
    assert len(reports) == len(set(reports)) == 2
    pins = raster_map()
    assert set(pins) == {"room-cpu-v1", "room-detail-v1"}
    for colors in pins.values():
        assert set(colors) == {"#668676", "#ba684c", "#436486", "#d7bc94"}
        assert len(set(colors.values())) == 4 and all(
            re.fullmatch("[a-f0-9]{64}", v) for v in colors.values()
        )
    print(
        "Both report chains, 11 scripts, RGB references and four tint entries per profile matched"
    )


def matrix(revision="r2"):
    review = ROOT / f"docs/stage-1/remediation-{revision}.md"
    text = review.read_text()
    assert "Stage 2 entry — FAIL" in text
    rows = [
        line.strip("|").split("|")
        for line in text.splitlines()
        if re.match(r"^\| \d\d · ", line)
    ]
    assert len(rows) == 13
    with (ROOT / "docs/requirements/requirement-test-links.csv").open(newline="") as fh:
        index = {(r["Requirement ID"], r["Test ID"]) for r in csv.DictReader(fh)}
    pattern = r"([A-Z]+-FR-\d+) ([A-Z]+-QA-\d+)"
    actual = set()
    for i, row in enumerate(rows, 1):
        assert len(row) == 7 and all(cell.strip() for cell in row)
        assert row[0].split()[0] == f"{i:02}" and "](" in row[4]
        expected = "PASS" if i in {4, 5, 8, 9, 10} else "PASS_WITH_WARNINGS"
        if revision in {"r4", "r5", "r6"} and i == 7:
            expected = "FAIL"
        assert row[1].strip() == expected
        pairs = set(re.findall(pattern, row[3]))
        assert pairs and pairs <= index
        actual.update(pairs)
    assert len(actual) == 26 and actual == set(
        re.findall(pattern, original.REVIEW.read_text())
    )
    for page in [
        review,
        ROOT / f"harness/code_review/stage-1-{revision}.md",
        *(HERE.parent / revision).rglob("*.md"),
    ]:
        for link in re.findall(r"\]\(([^)]+)\)", page.read_text()):
            assert (page.parent / link).is_file(), link
    result = (
        "seven warnings, one failure"
        if revision in {"r4", "r5", "r6"}
        else "eight warnings"
    )
    print(
        f"{revision.upper()} reconciled 13 rows and 26 source pairs. Five local passes, {result}. Stage 2 FAIL."
    )


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("enable assertions")
    original.main()
    receipts()
    matrix()
