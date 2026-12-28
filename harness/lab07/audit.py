"""Run on the private capture directory, emitting only synthetic metrics."""

from hashlib import sha256
import json
from pathlib import Path
import sys
from math import dist
from adapters import build
from model import Snapshot, digest
from coordinates import point


def audit(folder):
    index = json.loads((folder / "index.json").read_bytes())
    cases = {}
    facts = {}
    for name, checksum in index["observations"].items():
        if "-FX" not in name:
            continue
        b = (folder / name).read_bytes()
        if sha256(b).hexdigest() != checksum:
            raise ValueError("campaign mismatch")
        raw = json.loads(b)
        tool = name.split("-")[0]
        if (
            not raw["identical_reports"]
            or digest_repeat(raw["import"]) != raw["repeat_sha256"]
        ):
            raise ValueError("worker drift")
        for mode in ["import", "missing"]:
            if mode not in raw:
                continue
            label = name[:-5] + "-" + mode
            blob = build(raw, tool, mode)
            if blob != build(json.loads(b), tool, mode):
                raise ValueError("non-deterministic")
            snap = Snapshot.model_validate_json(blob)
            next_run = Snapshot.model_validate_json(build(raw, tool, mode, "trial-02"))
            if snap.scene != next_run.scene or snap.baseline.id == next_run.baseline.id:
                raise ValueError("run lineage")
            scene = snap.scene
            if mode == "missing" and scene.assets[0].state != "missing":
                raise ValueError("silent map substitution")
            if mode == "import" and "FX02" in name:
                expected = "scene.json" if tool == "fbx" else "ifc.json"
                # Fresh FBX exports can change source hashes. Compare only the same instance.
                stored = Snapshot.model_validate_json(
                    Path(__file__).with_name(expected).read_bytes()
                )
                if stored.source.sha256 == snap.source.sha256 and stored != snap:
                    raise ValueError("snapshot changed")
            residuals = []
            meshes = {m.id: m for m in scene.meshes}
            for o in scene.objects:
                if not o.mesh:
                    continue
                vertices = [point(o.world, v) for v in meshes[o.mesh].vertices]
                facts[label, o.name] = vertices
                inv = raw[mode]["inventory"]
                if tool == "fbx":
                    expected = inv["objects"][o.name]["vertices_m"]
                    residuals.extend(
                        dist(v, w) for v, w in zip(vertices, expected, strict=True)
                    )
                else:
                    expected = next(
                        x["bounds_m"] for x in inv if x["guid"] == o.sourceId
                    )
                    residuals.extend(
                        dist([fn(col) for col in zip(*vertices)], corner)
                        for fn, corner in zip([min, max], expected)
                    )
            cases[label] = dict(
                source=snap.source.sha256,
                baseline=snap.baseline.id,
                objects=len(scene.objects),
                sceneHash=digest(scene.model_dump(mode="json")),
                workerRepeats=raw["attempts"],
                identicalReplay=True,
                maxResidualM=max(residuals),
                eligibility=snap.run.eligibility,
            )
    if len(cases) != 5:
        raise ValueError("missing controls")
    result = {}
    for fmt, names in [
        ("ifc", ["Bench A", "Bench B"]),
        ("fbx", ["Left", "Right", "UnitA", "UnitB", "Slab", "Lintel"]),
    ]:
        for name in names:
            a, b = [facts[fmt + "-" + f + "-import", name] for f in ("FX01", "FX02")]
            result[name] = max(dist(x, y) for x, y in zip(a, b, strict=True))
    return dict(campaign=index["utc"], cases=cases, pairedLandmarkMaxDistanceM=result)


def digest_repeat(record):
    return sha256(json.dumps(record, sort_keys=True).encode()).hexdigest()


if __name__ == "__main__":
    print(json.dumps(audit(Path(sys.argv[1])), indent=2))
