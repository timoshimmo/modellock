"""E09-09. Synthetic author-intent labels against frozen R1, without file import."""

from collections import Counter
from copy import deepcopy
from hashlib import sha256
import json
import math
from pathlib import Path

from harness.remediation.precision import replay
from model import seal  # loaded from Lab 07 by replay

PINS = {
    "remediation/precision/replay.py": "98bae258311eaebaccd78801c91e9ca7073d977491a7fa54fa4053941d5d0e61",
    "lab08/assurance.py": "5141b7f8806d29470cafda534618dfbf3caca4ab0684bf0fd98c1a5077573e50",
}
# CCW outlines in integer millimetres, extrusion thickness and placement.
DESIGNS = {
    "gusset": ([(0, 0), (731, 0), (0, 307)], 51, 715),
    "step": (
        [(0, 0), (940, 0), (940, 230), (401, 230), (401, 681), (0, 681)],
        103,
        4117,
    ),
    "chamfer": ([(0, 0), (585, 0), (841, 256), (841, 709), (0, 709)], 141, 158421),
}
# These values select existing profile code paths only. No importer was invoked.
MOCK = {
    "IFC4": ("ifc-07", dict(ifcopenshell="0.8.4", header="IfcOpenShell 0.8.4-e8eb5e4")),
    "FBX7400": (
        "fbx-07",
        dict(blender="4.3.2", io_scene_fbx=[5, 12, 5], binary_version=7400),
    ),
}


def matrix(x=0, y=0, z=0):
    return [1, 0, 0, x, 0, 1, 0, y, 0, 0, 1, z, 0, 0, 0, 1]


def evaluate(name, scale):
    outline, thickness, offset = DESIGNS[name]
    n = len(outline)
    vertices = [
        [scale(x), scale(y), scale(z)] for z in (0, thickness) for x, y in outline
    ]
    faces = [list(reversed(range(n))), list(range(n, 2 * n))]
    for i in range(n):
        j = (i + 1) % n
        faces.append([i, j, j + n, i + n])
    x = scale(offset)

    def node(key, kind, local, world, parent=None):
        return dict(
            id=key,
            name=key,
            sourceId=key,
            kind=kind,
            local=local,
            world=world,
            parent=parent,
            visible=True,
            metadata={},
            mesh="plate" if kind == "MESH" else None,
        )

    objects = [node("rack", "GROUP", matrix(x), matrix(x))]
    for key, mm in (("inner", 143), ("outer", 2163)):
        y = scale(mm)
        objects.append(node(key, "MESH", matrix(y=y), matrix(x, y), "rack"))
    objects.append(node("view", "CAMERA", matrix(z=4), matrix(z=4)))
    camera = dict(
        objectId="view",
        name="view",
        type="PERSP",
        lens=47,
        sensor_width=36,
        clip_start=scale(43),
        clip_end=500,
        shift_x=0,
        shift_y=0,
    )
    return dict(
        name=name,
        objects=objects,
        meshes=[dict(id="plate", vertices=vertices, faces=faces)],
        materials=[],
        assets=[],
        lights=[],
        cameras=[camera],
        activeCamera="view",
        environment=dict(rgb=None),
        warnings=[],
        variants=[],
    )


def snapshot(name, fmt, scale):
    adapter, metadata = MOCK[fmt]
    return json.loads(
        seal(
            dict(
                schemaVersion="0.7.0",
                project=dict(id="R2-synthetic"),
                source=dict(
                    sha256=replay.lab.digest(DESIGNS[name]),
                    format=fmt,
                    fixture="synthetic-" + name,
                    metadata=dict(observed=metadata, mock=True),
                ),
                run=dict(
                    id="mock-" + fmt + "-" + name,
                    adapter=adapter,
                    settings=dict(simulated=True),
                    eligibility="BLOCKED",
                ),
                frame=dict(
                    unit="m",
                    up="Z",
                    handedness="right",
                    origin=[0, 0, 0],
                    adapterToWorld=matrix(),
                    worldToAdapter=matrix(),
                ),
                scene=evaluate(name, scale),
            )
        )
    )


def cases(name, fmt, base):
    for label, scale in (
        ("repeat", lambda mm: mm / 1000),
        ("multiply", lambda mm: mm * 0.001),
        ("via-cm", lambda mm: mm / 10 / 100),
    ):
        child = snapshot(name, fmt, scale)
        child["baseline"] = base["baseline"]
        for dim in ("geometry", "camera"):
            yield label, dim, "SAME", child
    child = deepcopy(base)
    for point in child["scene"]["meshes"][0]["vertices"]:
        if point[2]:
            point[2] = math.nextafter(point[2], math.inf)
    yield "thicken-ulp", "geometry", "CHANGED", child
    child = deepcopy(base)
    for field in ("local", "world"):
        child["scene"]["objects"][2][field][7] += 0.001
    yield "slide-1mm", "geometry", "CHANGED", child
    child = deepcopy(base)
    camera = child["scene"]["cameras"][0]
    camera["clip_start"] = math.nextafter(camera["clip_start"], math.inf)
    yield "near-ulp", "camera", "CHANGED", child
    child = deepcopy(base)
    child["scene"]["meshes"][0]["faces"].pop()
    yield "incomplete-shell", "geometry", "BLOCKED", child


def distances(scene, dim):
    if dim == "camera":
        return [scene["cameras"][0]["clip_start"]]
    return [a for point in scene["meshes"][0]["vertices"] for a in point] + [
        o[k][i]
        for o in scene["objects"]
        if o["kind"] != "CAMERA"
        for k in ("local", "world")
        for i in (3, 7, 11)
    ]


def score(oracle, actual):
    if oracle == "BLOCKED":
        return "blocked" if actual == "BLOCKED" else "unsafe"
    if actual == "BLOCKED":
        return "abstain"
    return ("T" if oracle == actual else "F") + ("P" if actual == "CHANGED" else "N")


def run():
    for file, pin in PINS.items():
        if (
            sha256(
                (Path(__file__).resolve().parents[2] / file).read_bytes()
            ).hexdigest()
            != pin
        ):
            raise ValueError("Changed evaluator: " + file)
    output = {
        "scope": "synthetic mocked profile selectors only",
        "pins": PINS,
        "runs": [],
    }
    for fmt in MOCK:
        for name in DESIGNS:
            base = snapshot(name, fmt, lambda mm: mm / 1000)
            pin = replay.lab.digest(replay.lab.manifest(base))
            rows = []
            for label, dim, expected, child in cases(name, fmt, base):
                report = replay.compare(base, child, pinned=pin)
                if report["delivery"] != "BLOCKED" or report["manifest"] != pin:
                    raise ValueError("guard violated")
                delta = max(
                    abs(a - b)
                    for a, b in zip(
                        distances(base["scene"], dim),
                        distances(child["scene"], dim),
                        strict=True,
                    )
                )
                rows.append(
                    dict(
                        case=label,
                        dimension=dim,
                        expected=expected,
                        lab08=report["old"][dim],
                        r1=report["comparison"][dim],
                        maxInputDeltaM=delta,
                        candidate=report["candidate"],
                    )
                )
            output["runs"].append(
                dict(
                    mock=fmt,
                    model=name,
                    manifest=pin,
                    profile=report["profile"],
                    rows=rows,
                )
            )
    output["scores"] = {
        version: {
            dim: dict(
                Counter(
                    score(row["expected"], row[version])
                    for batch in output["runs"]
                    for row in batch["rows"]
                    if row["dimension"] == dim
                )
            )
            for dim in ("camera", "geometry")
        }
        for version in ("lab08", "r1")
    }
    return output


if __name__ == "__main__":
    print(json.dumps(run(), indent=2, sort_keys=True))
