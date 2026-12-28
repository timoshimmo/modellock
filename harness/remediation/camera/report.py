"""Cross-check fresh local lab06 outputs with independent wire observations."""

import json
from pathlib import Path
from hashlib import sha256
from struct import pack, unpack
import sys
import tempfile

from replay import run


def unique(rows):
    (entry,) = rows
    return entry


def compare(case, rows):
    def record(key):
        return unique((pos, vals) for kind, pos, vals in rows if kind == key)

    def prop(key, name):
        offset, value = unique(
            (pos, vals[4])
            for kind, pos, vals in rows
            if kind == key + ".P" and vals[0] == name
        )
        return dict(offset=offset, value=value)

    model_offset, model = record("Model")
    attr_offset, attr = record("NodeAttribute")
    connection = unique(
        pos for kind, pos, v in rows if kind == "C" and v == ["OO", attr[0], model[0]]
    )
    name = model[1].split("\x00")[0]
    authored = case["source"]["inventory"]
    imported = case["import"]["inventory"]
    if name != "View" or authored["active_camera"] != name:
        raise ValueError("unexpected camera")
    default = prop("Properties70", "DefaultCamera")
    unit = prop("Properties70", "UnitScaleFactor")
    if unit["value"] != 100:
        raise ValueError("expected centimetres per unit = 100")
    fields = {}
    for field, wire_name in [
        ("clip_start", "NearPlane"),
        ("clip_end", "FarPlane"),
        ("lens", "FocalLength"),
    ]:
        before = authored["objects"][name]["camera"][field]
        after = imported["objects"][name]["camera"][field]
        wire = prop("NodeAttribute", wire_name)
        value = wire["value"]
        fields[wire_name] = dict(
            authored=before,
            wire=wire,
            imported=after,
            exportDelta=value - before,
            importDelta=after - value,
            importedMatchesWireFloat32=unpack("<f", pack("<f", value))[0] == after,
        )
    return dict(
        model=dict(id=model[0], name=name, offset=model_offset),
        cameraAttribute=dict(
            id=attr[0], offset=attr_offset, connectionOffset=connection
        ),
        unitScaleFactor=unit,
        fields=fields,
        authoredActive=authored["active_camera"],
        wireDefault=default,
        importedActive=imported["active_camera"],
        defaultMatchesAuthored=default["value"] == name,
    )


def report(folder):
    def load(name):
        return json.loads((folder / "raw" / name).read_bytes())

    index = load("index.json")
    for name, expected in index["observations"].items():
        if sha256((folder / "raw" / name).read_bytes()).hexdigest() != expected:
            raise ValueError("evidence hash mismatch")
    case = load("fbx-FX02.json")
    for name, expected in case["inputs"].items():
        if (
            sha256((folder / "archive" / name).read_bytes()).hexdigest()
            != expected["sha256"]
        ):
            raise ValueError("archive hash mismatch")
    if {
        s["id"]: s["sha256"]
        for s in case["marker_checks"]
        if s["actual"] == "NO_MARKER"
    } != {k: v["sha256"] for k, v in case["inputs"].items()}:
        raise ValueError("marker check")
    target = Path(__file__).resolve().parent
    with tempfile.TemporaryDirectory() as tmp:
        scratch = Path(tmp)
        (scratch / "model.fbx").write_bytes((folder / "archive/model.fbx").read_bytes())
        (scratch / "model.fbx").chmod(0o400)
        # Reuse lab06 environment, timeout, resource and socket controls.
        rows = run.execute(scratch, str(target / "wire"), "import")
        if (
            sha256((scratch / "model.fbx").read_bytes()).hexdigest()
            != case["inputs"]["model.fbx"]["sha256"]
        ):
            raise ValueError("changed wire input")
    probe = load("probe.json")
    controls = load("screen.json") + probe["controls"]
    if not all(
        c["actual"] == c["expected"] and c["status"] == "PASS" for c in controls
    ):
        raise ValueError("control failed")
    results = {}
    for name in sorted(index["observations"]):
        if "-FX" not in name:
            continue
        record = load(name)
        results[name] = dict(
            inputs=record["inputs"],
            repeat=record["identical_reports"],
            losses={
                mode: record[mode]["losses"]
                for mode in ("import", "missing")
                if mode in record
            },
        )
    return dict(
        index=index,
        rights="Synthetic generator only. No publication or external intake approval.",
        controls=len(controls),
        probe=probe,
        cases=results,
        route="R07-FBX",
        exportSettings=case["source"]["settings"],
        importSettings=case["import"]["settings"],
        metadata=case["import"]["metadata"],
        markerChecks=case["marker_checks"],
        readerSHA256=sha256((target / "wire.py").read_bytes()).hexdigest(),
        eligibility="BLOCKED",
        camera=compare(case, rows),
    )


if __name__ == "__main__":
    print(
        json.dumps(report(Path(sys.argv[1])), sort_keys=True, indent=2, allow_nan=False)
    )
