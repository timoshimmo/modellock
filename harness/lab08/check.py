"""Validate exported evidence against its schemas, ledger and run summaries."""

from pathlib import Path
import json
import sys
from jsonschema import Draft202012Validator
from assurance import signature, digest, DIMS
from campaign import measure


def check(folder):
    def read(name):
        return json.loads((folder / name).read_bytes())

    summary = read("summary.json")
    for key, root in [("scripts", Path(__file__).parent), ("evidence", folder)]:
        for filename, expected in summary[key].items():
            assert signature(root / filename) == expected, filename
    schema = {}
    for name in ("report", "manifest"):
        doc = read(name + ".schema.json")
        Draft202012Validator.check_schema(doc)
        schema[name] = Draft202012Validator(doc)
    for tool, total in [("fbx", 33), ("ifc", 5)]:
        m = read(tool + ".manifest.json")
        schema["manifest"].validate(m)
        route = summary["routes"][tool]
        assert m["source"] == route["inputs"]["model." + tool]["sha256"]
        assert m["baseline"] == route["baseline"]
        assert m["profile"] == digest(
            read("profiles.json")[{"fbx": "FBX7400", "ifc": "IFC4"}[tool]]
        )
        rows = read(tool + ".runs.json")
        assert (
            len(rows)
            == len({r["id"] for r in rows})
            == route["executed"]
            == route["planned"]
            == total
        )
        if tool == "fbx":
            assert {r["id"][:3] for r in rows} == {f"M{i:02}" for i in range(1, 25)}
        for row in rows:
            r = row["report"]
            schema["report"].validate(r)
            assert r["profile"] == m["profile"] and r["manifest"] == digest(m)
            assert r["baseline"] == m["baseline"] and r["comparison"] == row["expected"]
            assert set(r["comparison"]) == set(DIMS) and r["delivery"] == "BLOCKED"
        for d in DIMS:
            assert measure(rows, d) == route["dimensions"][d]
    lineage = read("lineage.json")
    schema["report"].validate(lineage["restored"])
    audit = lineage["audit"]
    assert audit["immutable"] and len(set(audit["sceneDigests"])) == 1
    assert audit["manifest"] == digest(read("fbx.manifest.json"))
    assert [h["parent"] for h in audit["history"]] == [None, 0, 1]
    for plan, child in zip(audit["plans"], audit["history"][1:], strict=True):
        assert digest(plan) == child["approval"] and plan["after"] == child["overlays"]
    e = read("evaluated.json")
    assert (
        e["baseline"] == audit["baseline"]
        and e["source"] == audit["files"]["model.fbx"]
    )
    assert e["cases"]["plain"]["differences"] == {}
    assert e["cases"]["finish"]["differences"] == {"R07-UnitA": ["colors"]}
    assert e["cases"]["bevel"]["differences"] == {
        "R07-UnitA": ["faces", "slots", "vertices"]
    }
    tint = audit["history"][1]["overlays"][0]["tint"]
    assert all(
        abs(a - b) < 1e-7
        for a, b in zip(tint, e["cases"]["finish"]["tint"][:3], strict=True)
    )
    print(
        "38 reports, two manifests, scoped tint, rollback and evaluated controls checked"
    )


if __name__ == "__main__":
    check(Path(sys.argv[1]))
