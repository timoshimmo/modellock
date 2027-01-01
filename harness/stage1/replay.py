"""Rebuild the archived test history from the pinned assets in a temporary store."""

import csv
import json
from pathlib import Path
import re
import sys
import tempfile
from prototype import jobs, pipeline
from prototype.project import Project
from prototype.render.verify import check, unique


def replay(folder: Path):
    history = json.loads(
        (folder / "history.json").read_bytes(), object_pairs_hook=unique
    )
    assert history[1] == dict(action="upload", source=jobs.BLOCKED)
    assert history[-1]["action"] == "create"
    reports = []
    with tempfile.TemporaryDirectory() as tmp:
        project = Project(Path(tmp) / "copy.sqlite")
        with project.db:
            for path in [
                jobs.LAB / "stage1/blocked.fbx",
                jobs.SAMPLE,
                jobs.ROOT / "importer/expected.json",
                folder / "audit.json",
                folder / "facts.json",
                folder / "baseline.json",
                folder / "manifest.json",
            ]:
                project.store(path.read_bytes())
            for event in history:
                state = project.state()
                if event["action"] == "rollback":
                    assert len(reports) == 1 and all(event["verification"].values())
                if event["action"] == "render":
                    prefix = ("", "detail-")[len(reports)]
                    report = json.loads(
                        (folder / (prefix + "report.json")).read_bytes(),
                        object_pairs_hook=unique,
                    )
                    assert event == dict(action="render", report=report)
                    job = report["job"]
                    assert job["profile"] == (
                        "room-detail-v1" if prefix else "room-cpu-v1"
                    )
                    assert [e["status"] for e in job["events"]] == [
                        *pipeline.ACTIVE,
                        "COMPLETE",
                    ]
                    assert job["usage"]["completed"] == 1
                    assert job["usage"]["charges"] == job["usage"]["gpuSeconds"] == 0
                    assert (
                        state["phase"] == "APPLIED"
                        and state["job"]["status"] == "VERIFYING"
                    )
                    png = (folder / (prefix + "still.png")).read_bytes()
                    capture = (folder / (prefix + "capture.json")).read_bytes()
                    assert project.store(png) == report["png"]
                    assert project.store(capture) == report["capture"]
                    checks = check(
                        jobs.encode(state["scene"]),
                        json.loads(capture, object_pairs_hook=unique),
                        png,
                        job["profile"],
                        pipeline.token(job),
                    )
                    jobs.validate_checks(png, checks)
                    assert all(report[k] == v for k, v in checks.items())
                    assert report["lineage"]["delivery"] == "BLOCKED"
                    assert report["lineage"]["missing"] == []
                    assert job["diagnostics"]["image"]["status"] == "PASS"
                    assert report["id"] == jobs.digest(
                        {k: v for k, v in report.items() if k != "id"}
                    )
                    reports.append(report)
                if event is history[-1]:
                    assert [item["report"] for item in state["outputs"]] == reports
                    assert state["references"][state["importRun"]] == [
                        r["id"] for r in reports
                    ]
                    for report in reports:
                        record = state["records"][report["id"]]
                        assert not record["missing"] and len(record["links"]) == 15
                        assert record["turns"] == report["lineage"]["conversation"]
                        for node in [*record["links"].values(), *record["turns"]]:
                            assert report["id"] in state["references"][node]
                    a, b = [r["lineage"] for r in reports]
                    assert a["view"]["parent"] is None
                    assert b["view"]["parent"] == reports[0]["job"]["id"]
                    assert a["view"]["camera"] == b["view"]["camera"]
                    assert a["view"]["name"] == b["view"]["name"] == "Interior"
                    assert a["version"] < b["version"]
                    for k in ("baseline", "manifest", "source", "project", "camera"):
                        assert a[k] == b[k]
                    for k in ("materials", "operation", "scene", "approval"):
                        assert a[k] != b[k]
                project.append(state["revision"], event)
            result = project.state()
            assert result["phase"] == "EMPTY" and result["outputs"] == []
        project.db.close()
    print(
        "Two evaluated captures, revision chain and reset matched",
        *[r["png"] for r in reports],
    )


def trace():
    docs = jobs.ROOT.parent / "docs"
    index = docs / "requirements/requirements-traceability.csv"
    with index.open(newline="") as f:
        pairs = {(r["Requirement ID"], r["QA test ID"]) for r in csv.DictReader(f)}
    text = (docs / "stage-1/README.md").read_text()
    text += (docs / "stage-1/conversation.md").read_text()
    text += (docs / "stage-1/rendering.md").read_text()
    ids = set(re.findall(r"[A-Z]+-FR-\d{3}", text))
    assert len(ids) >= 44
    for code in ids:
        assert (code, code.replace("-FR-", "-QA-")) in pairs, code
    for page in [
        docs / "stage-1/README.md",
        docs / "stage-1/conversation.md",
        docs / "stage-1/rendering.md",
        jobs.LAB / "stage1/ai/eval/README.md",
        jobs.ROOT.parent / "PLANS.md",
        *jobs.ROOT.rglob("*.md"),
    ]:
        for link in re.findall(r"\]\(([^)]+)\)", page.read_text()):
            assert (page.parent / link).exists(), link
    print(len(ids), "source pairs and local links matched")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("enable assertions")
    replay(Path(sys.argv[1]))
    trace()
