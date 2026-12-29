"""R4 consistency, evidence joins and release boundary. No approval path."""

import csv
import json
import hashlib
import re
from pathlib import Path
from record import CASES, OUTPUTS, HERE, compare

DOCS = Path("docs/stage-0")


def rows(path):
    with path.open(newline="") as stream:
        return list(csv.DictReader(stream))


def review():
    cells = rows(HERE / "routes.csv")
    expected = rows(DOCS / "route-access.csv")
    assert len(cells) == 18
    assert [(r["cell"], r["application"], r["format"]) for r in cells] == [
        (r["route_id"], r["application"], r["format"]) for r in expected
    ]
    for r in cells:
        assert r["registry"] == "Not Validated"
        assert r["R4 execution"] == (
            "PARTIAL_CONTROLS" if r["cell"].startswith("R07-") else "NOT_RUN"
        )
    first, second = json.loads((HERE / "runs.json").read_text())
    compare(second, first)
    fixtures = rows(HERE / "fixtures.csv")
    assert len(fixtures) == 6
    for case in CASES:
        for run in (first, second):
            files = run[case]["files"]
            assert set(files) == set(OUTPUTS)
            assert all(
                v["bytes"] > 0 and re.fullmatch("[a-f0-9]{64}", v["sha256"])
                for v in files.values()
            )
        assert first[case]["native_ids"] != second[case]["native_ids"]
        files = second[case]["files"]
        for name in ("source", "fbx", "ifc", "native"):
            data = (HERE / case / (name + ".json")).read_bytes()
            assert files[name + ".json"] == dict(
                bytes=len(data), sha256=hashlib.sha256(data).hexdigest()
            )

        def read(name):
            return json.loads((HERE / case / (name + ".json")).read_text())

        fbx, native, custom = map(read, ("fbx", "native", "ifc"))
        assert native["native_ids_match"] and native["validation_statements"] == 0
        assert native["reader"] == custom["writer_and_reader"] == "0.8.4"
        assert len(native["objects"]) == 2 and all(
            o["oriented_triangles_equal"] for o in native["objects"]
        )
        assert fbx["fixture"] == case and all(
            g["faces_equal"] and g["maximum_distance_m"] > 0
            for g in fbx["geometry"].values()
        )
        if case == "FX02":
            assert (
                fbx["mapping"]["applied"] is False and fbx["observed"]["active"] is None
            )
            assert {"active", "Stone.Coat Weight", "Copper.Coat Weight"} <= set(
                fbx["losses"]
            )
            assert native["omitted_active"] == custom["omitted_active"] == "Primary"
        for label, file in (
            ("fbx", "model.fbx"),
            ("ifc", "model.ifc"),
            ("native", "native.ifc"),
        ):
            [row] = [r for r in fixtures if r["Fixture ID"] == f"R4-{case}-{label}"]
            assert (
                row["Registry status"] == "Not Validated"
                and row["File SHA-256"] == files[file]["sha256"]
            )
            assert row["Evidence link"] == f"{case}/{label}.json"
    report = (DOCS / "remediation-r4.md").read_text()
    matrix = re.findall(r"^\| (\d\d) \| ([A-Z ]+) \|", report, re.M)
    assert matrix == [
        (f"{i:02}", "PASS" if i in (1, 5, 6, 7, 8) else "FAIL") for i in range(1, 15)
    ]
    pairs = {
        (r["Requirement ID"], r["Test ID"])
        for r in rows(Path("docs/requirements/requirement-test-links.csv"))
    }
    anchors = re.findall(r"([A-Z]+-FR-\d{3}) / ([A-Z]+-QA-\d{3})", report)
    assert len(anchors) >= 4 and set(anchors) <= pairs and "HOLD Stage 1" in report
    print("R4 two partial cells, 16 NOT_RUN. Prompt 10 HOLD.")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    review()
