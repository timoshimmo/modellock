"""E04 read benchmark for two fixed local controls. No external USD inputs."""

import hashlib
import json
import math
import os
from pathlib import Path
import platform
import statistics
import subprocess
import sys
import tempfile
import time

HERE = Path(__file__).resolve().parent
FIELDS = ("id", "sourceId", "name", "kind", "parent", "mesh", "visible")
TRIALS = 7


def project(snapshot, path):
    from pxr import Gf, Usd, UsdGeom

    stage = Usd.Stage.CreateNew(str(path))
    UsdGeom.SetStageUpAxis(stage, UsdGeom.Tokens.z)
    UsdGeom.SetStageMetersPerUnit(stage, 1.0)
    meshes = {m["id"]: m for m in snapshot["scene"]["meshes"]}
    for index, obj in enumerate(snapshot["scene"]["objects"]):
        prim = UsdGeom.Xform.Define(stage, f"/O{index}")
        for key in FIELDS[:-1]:
            if obj[key] is not None:
                prim.GetPrim().SetCustomDataByKey(key, obj[key])
        prim.AddTransformOp().Set(Gf.Matrix4d(*obj["world"]).GetTranspose())
        prim.GetPrim().SetCustomDataByKey(
            "slots", json.dumps([obj["materials"], obj["faceSlots"]])
        )
        if obj["visible"] is None:
            prim.GetPrim().SetCustomDataByKey("visibilityUnknown", True)
        elif not obj["visible"]:
            prim.MakeInvisible()
        if obj["mesh"] is not None:
            data = meshes[obj["mesh"]]
            shape = UsdGeom.Mesh.Define(stage, f"/O{index}/Geometry")
            shape.CreateSubdivisionSchemeAttr("none")
            shape.CreatePointsAttr(data["vertices"])
            shape.CreateFaceVertexCountsAttr([len(face) for face in data["faces"]])
            shape.CreateFaceVertexIndicesAttr(
                [i for face in data["faces"] for i in face]
            )
    stage.GetRootLayer().Save()


def query_usd(path):
    from pxr import Usd, UsdGeom

    stage = Usd.Stage.Open(str(path))
    if (
        UsdGeom.GetStageUpAxis(stage) != "Z"
        or UsdGeom.GetStageMetersPerUnit(stage) != 1
    ):
        raise ValueError("Unexpected stage basis")
    results = []
    for prim in stage.GetPseudoRoot().GetChildren():
        obj = {key: prim.GetCustomDataByKey(key) for key in FIELDS[:-1]}
        xf = UsdGeom.Xform(prim)
        obj["materials"], obj["faceSlots"] = json.loads(
            prim.GetCustomDataByKey("slots")
        )
        obj["visible"] = (
            None
            if prim.GetCustomDataByKey("visibilityUnknown")
            else xf.ComputeVisibility() != "invisible"
        )
        obj["world"] = [
            v for row in xf.GetLocalTransformation().GetTranspose() for v in row
        ]
        mesh = UsdGeom.Mesh(prim.GetChild("Geometry"))
        if mesh:
            indices = iter(mesh.GetFaceVertexIndicesAttr().Get())
            obj["faces"] = [
                [next(indices) for _ in range(n)]
                for n in mesh.GetFaceVertexCountsAttr().Get()
            ]
            obj["vertices"] = [list(point) for point in mesh.GetPointsAttr().Get()]
        results.append(obj)
    return results


def query_json(snapshot):
    meshes = {m["id"]: m for m in snapshot["scene"]["meshes"]}
    records = []
    for obj in snapshot["scene"]["objects"]:
        row = {key: obj[key] for key in (*FIELDS, "world", "materials", "faceSlots")}
        if obj["mesh"] is not None:
            mesh = meshes[obj["mesh"]]
            row.update(vertices=mesh["vertices"], faces=mesh["faces"])
        records.append(row)
    return records


def worker(mode, folder):
    if mode != "internal":
        from pxr import Usd

        if Usd.GetVersion() != (0, 26, 11):
            raise ValueError("Requires usd-core 26.11")
    trials = []
    for _ in range(TRIALS):
        start = time.perf_counter_ns()
        snapshot = (
            json.loads((folder / "graph.json").read_bytes()) if mode != "usd" else None
        )
        internal = query_json(snapshot) if snapshot else None
        projection = (
            query_usd(folder / "projection.usdc") if mode != "internal" else None
        )
        trials.append((time.perf_counter_ns() - start) / 1e6)
    peak = next(
        int(line.split()[1])
        for line in Path("/proc/self/status").read_text().splitlines()
        if line.startswith("VmHWM:")
    )
    print(
        json.dumps(
            dict(
                load_query_ms=trials,
                median_ms=statistics.median(trials),
                process_peak_kib=peak,
                internal=internal,
                projection=projection,
                graph_digest=hashlib.sha256(encode(snapshot)).hexdigest()
                if snapshot
                else None,
            )
        )
    )


def encode(data):
    return json.dumps(
        data, sort_keys=True, separators=(",", ":"), allow_nan=False
    ).encode()


def points(obj):
    m = obj["world"]
    for x, y, z in obj.get("vertices", []):
        yield [m[i] * x + m[i + 1] * y + m[i + 2] * z + m[i + 3] for i in (0, 4, 8)]


def compare(reference, actual):
    expected = {o["id"]: o for o in reference}
    observed = {o["id"]: o for o in actual}
    if (
        len(expected) != len(reference)
        or len(observed) != len(actual)
        or expected.keys() != observed.keys()
    ):
        raise ValueError("Missing or duplicate occurrence ID")
    distances = []
    for key, src in expected.items():
        dst = observed[key]
        for field in (*FIELDS, "faces", "world", "materials", "faceSlots"):
            if src.get(field) != dst.get(field):
                raise ValueError((key, field))
        distances.extend(
            math.dist(a, b) for a, b in zip(points(src), points(dst), strict=True)
        )
    return dict(
        exact_attributes_and_topology=True,
        occurrence_count=len(expected),
        vertices=len(distances),
        moved_vertices=sum(d > 0 for d in distances),
        max_world_error_m=max(distances),
        rms_world_error_m=math.sqrt(statistics.mean(d * d for d in distances)),
    )


def run(source):
    raw = source.read_bytes()
    from model import Snapshot

    graph = Snapshot.model_validate_json(raw).model_dump(mode="json")
    reference = query_json(graph)
    result = dict(
        input_sha256=hashlib.sha256(raw).hexdigest(),
        baseline=graph["baseline"]["id"],
        schema=graph["schemaVersion"],
        inventory={k: len(v) for k, v in graph["scene"].items() if isinstance(v, list)},
    )
    with tempfile.TemporaryDirectory() as folder:
        root = Path(folder)
        binary = root / "projection.usdc"
        compact = root / "graph.json"
        compact.write_bytes(encode(graph))
        project(graph, binary)
        for mode, paths in (
            ("internal", [compact]),
            ("usd", [binary]),
            ("hybrid", [compact, binary]),
        ):
            data = json.loads(
                subprocess.check_output(
                    [
                        sys.executable,
                        "-c",
                        "from compare import worker, Path, sys; worker(sys.argv[1], Path(sys.argv[2]))",
                        mode,
                        folder,
                    ],
                    cwd=HERE,
                    env={**os.environ, "PXR_WORK_THREAD_LIMIT": "4"},
                )
            )
            internal = data.pop("internal")
            projection = data.pop("projection")
            data["bytes"] = sum(p.stat().st_size for p in paths)
            if internal is not None:
                if data["graph_digest"] != hashlib.sha256(encode(graph)).hexdigest():
                    raise ValueError("Full snapshot changed")
                data["authority"] = compare(reference, internal)
            if projection is not None:
                data["projection"] = compare(reference, projection)
            result[mode] = data
    return result


if __name__ == "__main__":
    output = dict(
        python=platform.python_version(), system=platform.platform(), usd_core="26.11"
    )
    for filename in ("scene.json", "ifc.json"):
        output[filename] = run(HERE / filename)
    print(json.dumps(output, allow_nan=False, indent=2))
