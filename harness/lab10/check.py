"""Audit the E09 hold packet. Passing confirms consistency, never Stage 1 entry."""

import csv
from hashlib import sha256
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[2]
STAGE = ROOT / "docs/stage-0"
HERE = Path(__file__).resolve().parent


def rows(path):
    with path.open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def manifest():
    files = [
        STAGE / name
        for name in (
            "coverage.csv",
            "fixture-catalogue.csv",
            "route-access.csv",
            "exit-blockers.md",
            "exit-review.md",
        )
    ]
    for area in ("ingestion", "scene", "geometry", "rendering"):
        files.extend(p for p in (STAGE / area).rglob("*") if p.is_file())
    files.extend(ROOT.glob("harness/code_review/exit-*.md"))
    files.extend(ROOT.glob("harness/lab07/*.json"))
    files.append(ROOT / "harness/code_review/prompt-10.md")
    files.extend(ROOT.glob("harness/lab10/*.json"))
    files.extend(ROOT.glob("harness/lab10/*.py"))
    files.extend(
        ROOT / "docs" / name
        for name in (
            "governance/blocker-register.csv",
            "governance/approval-matrix.md",
            "requirements/requirements-traceability.csv",
            "requirements/test-inventory.csv",
            "requirements/requirement-test-links.csv",
            "architecture/adr/ADR-006.md",
            "architecture/adr/ADR-010.md",
        )
    )
    return "".join(
        f"{sha256(p.read_bytes()).hexdigest()}  {p.relative_to(ROOT)}\n"
        for p in sorted(files)
    )


def inventory(objects):
    keys = {o["id"]: o["sourceId"] for o in objects}
    assert len(keys) == len(objects) == len(set(keys.values()))
    return {
        o["sourceId"]: (
            o["kind"],
            keys[o["parent"]] if o["parent"] else None,
            o["local"],
            o["world"],
        )
        for o in objects
    }


def check():
    matrix = rows(STAGE / "ingestion/evidence/matrix.csv")
    slots = {r["route_id"] for r in rows(STAGE / "route-access.csv")}
    assert {r["route_id"] for r in matrix} == slots | {"LAB-IFC"}
    assert {r["route_id"] for r in matrix if r["test_status"] == "NOT_RUN"} == slots - {
        "R07-FBX"
    }
    assert all(r["publication"] == "BLOCKED" for r in matrix)
    for name in ("ifc", "fbx"):
        snapshot = "scene" if name == "fbx" else "ifc"
        scene = json.loads((ROOT / f"harness/lab07/{snapshot}.json").read_text())
        proof = json.loads(
            (STAGE / f"geometry/evidence/{name}.manifest.json").read_text()
        )
        assert scene["run"]["id"] == proof["run"]
        assert (scene["source"]["sha256"] == proof["source"]) == (name == "ifc")
        assert inventory(scene["scene"]["objects"]) == inventory(proof["objects"])
        for r in json.loads(
            (STAGE / f"geometry/evidence/{name}.runs.json").read_text()
        ):
            assert r["report"]["delivery"] == "BLOCKED"
            assert r["report"]["finalRender"] == "NOT_RUN"
            assert r["expected"] == r["report"]["comparison"]
    refs = {
        r["id"]: r
        for r in map(
            json.loads, (STAGE / "rendering/runs.jsonl").read_text().splitlines()
        )
    }
    repeated = json.loads((HERE / "replay.json").read_text())
    pixels = json.loads((HERE / "pixels.json").read_text())
    assert len(repeated) == 4
    assert {r["id"] for r in repeated} == {
        k for k in refs if k.startswith(("FX02-preview-101-", "FX02-draft-101-"))
    }
    for r, p in zip(repeated, pixels, strict=True):
        original = refs[r["id"]]
        assert r["exit"] == 0 and r["id"] == p["id"]
        for key in ("job", "adapter", "texture", "version", "geometryAudit"):
            assert r[key] == original[key]
        assert r["geometryAudit"]["eligibility"] == "BLOCKED"
        assert p["changedChannels"] == p["maxAbsolute"] == 0
        assert (original["output"] != r["output"]) == bool(p["differingHeaderStrings"])
    blockers = rows(ROOT / "docs/governance/blocker-register.csv")
    assert len(blockers) == 183 and all(r["Owner"] and r["Approver"] for r in blockers)
    critical = {r["Blocker ID"] for r in blockers if r["Severity"] == "Critical"}
    assert len(critical) == 6 and all(
        k in (STAGE / "exit-blockers.md").read_text() for k in critical
    )
    register = (STAGE / "exit-review.md").read_text()
    decisions = re.findall(
        r"^\| (\d\d) \| (PASS|FAIL|CONDITIONAL PASS) \|", register, re.M
    )
    assert [k for k, v in decisions] == [f"{i:02}" for i in range(1, 15)]
    assert {k for k, v in decisions if v == "PASS"} == {"01", "05", "06", "08"}
    assert "CONDITIONAL PASS" not in dict(decisions).values() and "HOLD" in register
    trace = rows(STAGE / "coverage.csv")
    assert len(trace) == 171
    assert len({r["requirement"] for r in trace} - {""}) == 101
    assert len({r["test"] for r in trace} - {""}) == 134


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run with assertions enabled")
    check()
    path = HERE / "evidence.sha256"
    if sys.argv[1:] == ["--index"]:
        with path.open("x") as f:
            f.write(manifest())
    assert path.read_text() == manifest(), "E09 evidence set changed"
    print(len(manifest().splitlines()), "files checked. Stage 1 HOLD")
