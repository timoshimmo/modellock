"""Validate scoped R07 observations and the original exit matrix."""

import csv
from hashlib import sha256
import json
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def read(name):
    return json.loads((HERE / name).read_bytes())


def registry():
    with (ROOT / "templates/compatibility-fixture-template.csv").open(
        newline=""
    ) as stream:
        yield next(csv.reader(stream))
    ifc = read("ifc/evidence.json")
    for index, run in enumerate(read("fbx/runs.json")):
        for family in ("FX01", "FX02"):
            for mode in ("ifc", "relative", "embedded"):
                native = mode == "ifc"
                if mode == "embedded" and family == "FX01":
                    continue
                sha = (
                    ifc[family]["runs"][index]["files"]["native.ifc"]
                    if native
                    else run[family][mode + ".fbx"]
                )["sha256"]
                yield [
                    f"R7-{family}-{mode}-{index + 1}",
                    "Blender / Bonsai",
                    "bpy 5.1.0" if native else "4.3.2+dfsg-2",
                    "Bonsai 0.8.5 / IfcOpenShell 0.8.5"
                    if native
                    else "io_scene_fbx 5.12.5",
                    "Plugin/Extension",
                    "IFC" if native else "FBX",
                    "IFC4" if native else "Binary 7400",
                    "ifc/export.py" if native else "fbx/job.py " + mode,
                    sha,
                    "IfcOpenShell 0.8.4"
                    if native
                    else "Blender 4.3.2 io_scene_fbx 5.12.5",
                    "12 solids with design drift",
                    "No input"
                    if family == "FX01"
                    else "Surface RGB only"
                    if native
                    else "Asset digests recovered with companions",
                    "No input"
                    if family == "FX01"
                    else "Omitted in handoff"
                    if native
                    else "Selection lost",
                    "Baked hierarchy" if native else "Coordinate drift",
                    "2026-12-30",
                    "Engineering review / human pending",
                    "Not Validated",
                    ("ifc" if native else "fbx") + "/evidence.json",
                ]


def check():
    with (HERE / "fixtures.csv").open(newline="") as f:
        saved = list(csv.reader(f))
    assert saved == list(registry()) and len(saved) == 11
    for row in saved[1:]:
        assert re.fullmatch("[a-f0-9]{64}", row[8]) and (HERE / row[-1]).is_file()
    reference = read("../r6/oracle/evidence.json")
    transport = read("fbx/transport.json")
    for mode, row in transport.items():
        assert row["delivery"] == "BLOCKED" and row["meshes"] == 12
        assert re.fullmatch("[a-f0-9]{64}", row["source"])
        assert set(row["images"]) == {"chart.bmp", "roughness.bmp"}
        for label, v in row["images"].items():
            assert v["external_exists"] is False
            expected = reference["designs"]["FX02"]["appearance"]["assets"][label[:-4]]
            if mode == "embedded":
                assert (
                    row["matches_with_companions"]
                    and v["packed"]
                    and v["sha256"] == expected["sha256"]
                    and v["size"] == [8, 8]
                )
            else:
                assert not v["packed"] and v["sha256"] is None and v["size"] == [0, 0]
    assert set(transport) == {"embedded", "relative"}
    report = read("assurance/evidence.json")
    assert len(report["comparisons"]) == 7
    for c in report["comparisons"].values():
        assert c["counts"] == {"CHANGED": 12}
        assert all(
            o["inward"] == 0 and o["triangles"] == 12 for o in c["objects"].values()
        )
    assert report["delivery"] == read("render/evidence.json")["delivery"] == "BLOCKED"
    assert (
        report["inputs"]["plate"]
        == sha256((HERE / "render/pair.png").read_bytes()).hexdigest()
    )
    vm = read("vm.json")
    prior = read("../r6/vm.json")
    assert vm["sha256"] == prior["sha256"] and vm["independent"] is False
    for old, new in zip(prior["runs"], vm["runs"], strict=True):
        for k in ("kind", "digest", "checks", "delivery", "uid"):
            assert old[k] == new[k]
        assert 0 < new["end"] - new["begin"] < 300
    docs = ROOT / "docs/stage-0"
    text = (docs / "remediation-r7.md").read_text()
    rows = re.findall(r"^\| (\d\d) \| ([A-Z ]+) \|", text, re.M)
    assert rows == [
        (f"{i:02}", "PASS" if i in (1, 5, 6, 7, 8) else "FAIL") for i in range(1, 15)
    ]
    assert "HOLD Stage 1" in text
    with (docs / "coverage.csv").open(newline="") as stream:
        pairs = {(r["requirement"], r["test"]) for r in csv.DictReader(stream)}
    refs = re.findall(r"([A-Z]+-FR-\d{3}) / ([A-Z]+-QA-\d{3})", text)
    assert len(refs) >= 5 and set(refs) <= pairs
    print(
        "R7 matched local records. Revit NOT_RUN. Five bounded passes, nine failures. Stage 1 HOLD."
    )


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    if sys.argv[1:] == ["registry"]:
        csv.writer(sys.stdout, lineterminator="\n").writerows(registry())
    else:
        check()
