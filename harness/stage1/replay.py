"""Rebuild the archived test history from the pinned assets in a temporary store."""

import csv
import json
from pathlib import Path
import re
import sys
import tempfile
from prototype import jobs
from prototype.project import Project
from prototype.render.verify import check, unique


def replay(folder: Path):
    history = json.loads((folder / "history.json").read_bytes())
    report = json.loads((folder / "report.json").read_bytes())
    assert history[-2] == dict(action="render", report=report)
    assert history[-1]["action"] == "rollback" and all(
        history[-1]["verification"].values()
    )
    assert history[1] == dict(action="upload", source=jobs.BLOCKED)
    png = (folder / "still.png").read_bytes()
    capture = (folder / "capture.json").read_bytes()
    with tempfile.TemporaryDirectory() as tmp:
        project = Project(Path(tmp) / "copy.sqlite")
        with project.db:
            for path in [
                jobs.LAB / "stage1/blocked.fbx",
                jobs.SAMPLE,
                jobs.ROOT / "importer/expected.json",
                folder / "baseline.json",
                folder / "manifest.json",
                folder / "still.png",
                folder / "capture.json",
            ]:
                project.store(path.read_bytes())
            for event in history:
                state = project.state()
                if event["action"] == "render":
                    assert state["phase"] == "APPLIED"
                    checks = check(
                        jobs.encode(state["scene"]),
                        json.loads(capture, object_pairs_hook=unique),
                        png,
                    )
                    jobs.validate_checks(png, checks)
                    assert all(report[k] == v for k, v in checks.items())
                project.append(state["revision"], event)
            result = project.state()
            assert (
                result["phase"] == "READY"
                and jobs.digest(result["scene"]) == jobs.pins()["scene"]
            )
        project.db.close()
    print(
        "Local history, exact evaluated checks, output identity and rollback matched",
        jobs.sha(png),
    )


def trace():
    docs = jobs.ROOT.parent / "docs"
    index = docs / "requirements/requirements-traceability.csv"
    with index.open(newline="") as f:
        pairs = {(r["Requirement ID"], r["QA test ID"]) for r in csv.DictReader(f)}
    text = (docs / "stage-1/README.md").read_text()
    text += (docs / "stage-1/conversation.md").read_text()
    ids = set(re.findall(r"[A-Z]+-FR-\d{3}", text))
    assert len(ids) >= 30
    for code in ids:
        assert (code, code.replace("-FR-", "-QA-")) in pairs, code
    for page in [
        docs / "stage-1/README.md",
        docs / "stage-1/conversation.md",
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
