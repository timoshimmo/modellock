"""Stage 0 diagnostic comparator. Never grants production verification."""

from collections import Counter
from copy import deepcopy
from hashlib import sha256
from pathlib import Path
import math
import sys
from typing import Literal

import numpy as np
from pydantic import BaseModel, ConfigDict

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lab07"))
from model import (
    Snapshot,
    Object,
    Mesh,
    Camera,
    Light,
    Material,
    Frame,
    Variant,
    Environment,
    digest,
    encode,
    Hash,
    Matrix,
    Vec,
)  # noqa: E402
from coordinates import point  # noqa: E402

BUILD = "strict-08.1"
DIMS = ("geometry", "camera", "appearance")
PROFILES = {
    "IFC4": dict(
        id="IFC4-LAB-1",
        route="LAB-IFC",
        exporter="IfcOpenShell 0.8.4",
        importer="IfcOpenShell 0.8.4",
        adapter="ifc-07",
        positionM=1e-12,
        linear=1e-12,
    ),
    "FBX7400": dict(
        id="FBX7400-LAB-1",
        route="R07-FBX",
        exporter="Blender 4.3.2+dfsg-2 / io_scene_fbx 5.12.5",
        importer="Blender 4.3.2+dfsg-2 / io_scene_fbx 5.12.5",
        adapter="fbx-07",
        positionM=1e-6,
        linear=1e-6,
    ),
}
for profile in PROFILES.values():
    profile.update(
        schemaVersion="0.7.0",
        verifier=BUILD,
        approval="PROPOSED",
        cameraExact=True,
        topology="ordered faces after proven vertex bijection",
        exclusions=[],
    )


class Record(BaseModel):
    model_config = ConfigDict(extra="forbid", allow_inf_nan=False)


class Protected(Record):
    id: str
    sourceId: str
    kind: str
    parent: str | None
    local: Matrix
    world: Matrix
    properties: Hash
    mesh: str | None
    vertices: int
    faces: int
    positions: Hash | None
    connectivity: Hash | None
    materialBoundaries: Hash
    boundsM: tuple[Vec, Vec] | None
    dimensionsM: Vec | None


class Manifest(Record):
    version: Literal["0.8.1"]
    project: str
    baseline: Hash
    source: Hash
    snapshot: Hash
    run: str
    schemaVersion: str
    profile: Hash
    objects: list[Protected]
    cameraLocks: dict[str, Hash]
    sceneProperties: Hash
    exclusions: tuple[()]


class Report(Record):
    version: Literal["0.8.1"]
    baseline: Hash
    manifest: Hash
    profile: Hash
    schemaVersion: str
    importer: str
    verifier: str
    revision: Hash
    candidate: Hash | None
    attempt: str
    evidence: Hash
    comparison: dict[
        Literal["geometry", "camera", "appearance"],
        Literal["SAME", "CHANGED", "BLOCKED"],
    ]
    details: dict[str, list[str]]
    maxima: dict[str, float]
    importFidelity: Literal["NOT_RUN"]
    finalRender: Literal["NOT_RUN"]
    delivery: Literal["BLOCKED"]


def index(rows, key="id"):
    items = {x[key]: x for x in rows}
    if len(items) != len(rows):
        raise ValueError("duplicate " + key)
    return items


def profile_for(base):
    fmt = base["source"]["format"]
    p = PROFILES[fmt]
    meta = base["source"]["metadata"]["observed"]
    valid = (
        meta["ifcopenshell"] == "0.8.4"
        and meta["header"] == "IfcOpenShell 0.8.4-e8eb5e4"
        if fmt == "IFC4"
        else meta["blender"] == "4.3.2"
        and meta["io_scene_fbx"] == [5, 12, 5]
        and meta["binary_version"] == 7400
    )
    if (
        not valid
        or base["run"]["adapter"] != p["adapter"]
        or base["schemaVersion"] != p["schemaVersion"]
    ):
        raise ValueError("unsupported toolchain")
    return p


def bounds(obj, mesh):
    pts = np.asarray([point(obj["world"], v) for v in mesh["vertices"]])
    lo, hi = pts.min(axis=0), pts.max(axis=0)
    return [lo.tolist(), hi.tolist()], (hi - lo).tolist()


def manifest(base):
    Snapshot.model_validate_json(encode(base), strict=True)
    p = profile_for(base)
    scene = base["scene"]
    meshes = index(scene["meshes"])
    records = []
    for obj in scene["objects"]:
        m = meshes.get(obj["mesh"])
        if m:
            quality(m)
        box, size = bounds(obj, m) if m else (None, None)
        records.append(
            dict(
                **{
                    k: obj[k]
                    for k in (
                        "id",
                        "sourceId",
                        "kind",
                        "parent",
                        "world",
                        "local",
                        "mesh",
                    )
                },
                properties=digest(obj),
                vertices=len(m["vertices"]) if m else 0,
                faces=len(m["faces"]) if m else 0,
                positions=digest(m["vertices"]) if m else None,
                connectivity=digest(m["faces"]) if m else None,
                materialBoundaries=digest([obj["materials"], obj["faceSlots"]]),
                boundsM=box,
                dimensionsM=size,
            )
        )
    return Manifest(
        version="0.8.1",
        project=base["project"]["id"],
        baseline=base["baseline"]["id"],
        source=base["source"]["sha256"],
        snapshot=digest(base),
        run=base["run"]["id"],
        schemaVersion=base["schemaVersion"],
        profile=digest(p),
        objects=records,
        cameraLocks={
            c["objectId"]: digest([c, index(scene["objects"])[c["objectId"]]])
            for c in scene["cameras"]
        },
        sceneProperties=digest(scene),
        exclusions=(),
    ).model_dump(mode="json")


def quality(m):
    if any(type(x) not in (int, float) for v in m["vertices"] for x in v):
        raise ValueError("invalid vertex coordinate")
    vertices = np.array(m["vertices"], dtype=float)
    if vertices.ndim != 2 or vertices.shape[1] != 3 or not np.isfinite(vertices).all():
        raise ValueError("invalid vertices")
    edges = Counter()
    for face in m["faces"]:
        if (
            len(face) < 3
            or len(set(face)) != len(face)
            or any(type(i) is not int or i < 0 or i >= len(vertices) for i in face)
        ):
            raise ValueError("degenerate index")
        polygon = vertices[face] - vertices[face[0]]
        area = np.sum(np.cross(polygon, np.roll(polygon, -1, axis=0)), axis=0)
        if not np.any(area) or not np.isfinite(area).all():
            raise ValueError("degenerate face")
        for a, b in zip(face, face[1:] + face[:1]):
            edges[tuple(sorted((a, b)))] += 1
    if not edges or any(n != 2 for n in edges.values()):
        raise ValueError("non-manifold edge or open shell")


def uv_bindings(mesh):
    """Compare UVs by face and bound vertex, letting winding vary independently."""
    out = []
    for layer in mesh["uv"]:
        corners = iter(layer)
        if len(layer) != sum(map(len, mesh["faces"])):
            raise ValueError("UV count")
        out.append([sorted((i, next(corners)) for i in face) for face in mesh["faces"]])
    return out


def normalize(x):
    f = x["frame"]
    if (
        f["unit"] not in ("m", "mm")
        or f["handedness"] not in ("left", "right")
        or f["up"] != "Z"
    ):
        raise ValueError("unknown basis")
    units = 1000 if f["unit"] == "mm" else 1
    flip = f["handedness"] == "left"
    signs = [-1 if flip else 1, 1, 1, 1]
    sc = x["scene"]
    if units != 1 or flip:
        for o in sc["objects"]:
            for k in ["local", "world"]:
                o[k] = [
                    v
                    * signs[i // 4]
                    * signs[i % 4]
                    / (units if i % 4 == 3 and i < 12 else 1)
                    for i, v in enumerate(o[k])
                ]
        for cam in sc["cameras"]:
            for key in ["clip_start", "clip_end"]:
                cam[key] /= units
        for m in sc["meshes"]:
            m["vertices"] = [
                [v * signs[i] / units for i, v in enumerate(row)]
                for row in m["vertices"]
            ]
            if flip:
                for layer in m["uv"]:
                    start = 0
                    for face in m["faces"]:
                        end = start + len(face)
                        layer[start:end] = reversed(layer[start:end])
                        start = end
                for face in m["faces"]:
                    face.reverse()
        f.update(unit="m", handedness="right")
    mapping = x.pop("vertexMap", {})
    for mid, order in mapping.items():
        m = index(sc["meshes"])[mid]
        if any(type(i) is not int for i in order) or sorted(order) != list(
            range(len(m["vertices"]))
        ):
            raise ValueError("unproven bijection")
        if any(
            type(i) is not int or not 0 <= i < len(order)
            for face in m["faces"]
            for i in face
        ):
            raise ValueError("invalid raw index")
        vertices = m["vertices"].copy()
        for i, j in enumerate(order):
            m["vertices"][j] = vertices[i]
        m["faces"] = [[order[i] for i in face] for face in m["faces"]]


def binding(base, expected, attempt="simulated-01", revision=0):
    return dict(
        project=base["project"]["id"],
        baseline=base["baseline"]["id"],
        mode="STRICT",
        revision=digest([base["baseline"]["id"], revision, expected]),
        profile=digest(profile_for(base)),
        attempt=attempt,
        verifier=BUILD,
        worker="synthetic-08",
        lease="lab-1",
        fence=1,
    )


def signature(path):
    return sha256(Path(path).read_bytes()).hexdigest()


def verify(
    base,
    candidate,
    approved=None,
    *,
    revision=0,
    pinned=None,
    expected=None,
    observed=None,
):
    """Compare against a trusted, externally pinned reference. Lab replay only."""
    approved = [] if approved is None else approved
    ref = manifest(base)
    p = profile_for(base)
    join = binding(base, approved, revision=revision)
    expected = join if expected is None else expected
    observed = expected if observed is None else observed
    states = dict.fromkeys(DIMS, "SAME")
    notes = {d: [] for d in DIMS}
    maxima = {}
    candidate_hash = None
    evidence_hash = digest(None)

    def mark(d, n, level="CHANGED"):
        notes[d].append(n)
        if states[d] != "BLOCKED":
            states[d] = level

    def numeric(label, a, b, limit):
        delta = float(
            np.max(np.abs(np.asarray(a, dtype=float) - np.asarray(b, dtype=float)))
        )
        if not math.isfinite(delta):
            raise ValueError("nonfinite residual")
        maxima[label] = delta
        if delta > limit:
            mark("geometry", label)

    def geo(a, b):
        left, right = [
            index([o for o in scene["objects"] if o["kind"] != "CAMERA"])
            for scene in (a, b)
        ]
        index(list(right.values()), "sourceId")
        lm, rm = index(a["meshes"]), index(b["meshes"])
        for name, t, u in [("objects", left, right), ("meshes", lm, rm)]:
            for k in sorted(t.keys() ^ u.keys()):
                mark("geometry", name + ".membership." + k)
        for mid in sorted(lm.keys() & rm.keys()):
            m, n = lm[mid], rm[mid]
            if n.keys() != m.keys():
                raise ValueError("mesh evidence fields")
            quality(n)
            if m["faces"] != n["faces"]:
                mark("geometry", mid + ".connectivity")
            if m["uv"] != n["uv"]:
                mark("geometry", mid + ".uv")
                if uv_bindings(m) != uv_bindings(n):
                    mark("appearance", mid + ".uv")
            if len(m["vertices"]) != len(n["vertices"]):
                mark("geometry", mid + ".count")
            else:
                numeric(
                    mid + ".coordinates", m["vertices"], n["vertices"], p["positionM"]
                )
        for key in sorted(left.keys() & right.keys()):
            s, t = left[key], right[key]
            if s.keys() != t.keys() or t["kind"] == "OPAQUE":
                raise ValueError("missing or opaque properties")
            for field in sorted(s):
                if field in ("local", "world"):
                    x, y = [np.asarray(obj[field]).reshape(4, 4) for obj in (s, t)]
                    numeric(
                        key + "." + field + ".linear", x[:3, :3], y[:3, :3], p["linear"]
                    )
                    numeric(
                        key + "." + field + ".translation",
                        x[:3, 3],
                        y[:3, 3],
                        p["positionM"],
                    )
                    if list(y[3]) != [0, 0, 0, 1]:
                        raise ValueError("invalid affine")
                elif digest(s[field]) != digest(t[field]):
                    mark("geometry", key + "." + field)
            if (t["parent"] == s["parent"] and t["parent"] in right) or not t["parent"]:
                parent = (
                    np.eye(4)
                    if not t["parent"]
                    else np.array(right[t["parent"]]["world"]).reshape(4, 4)
                )
                world = parent @ np.array(t["local"]).reshape(4, 4)
                if not np.allclose(
                    world, np.array(t["world"]).reshape(4, 4), rtol=1e-13, atol=1e-13
                ):
                    mark("geometry", key + ".inconsistent pose", "BLOCKED")
            if s["mesh"] and s["mesh"] == t["mesh"]:
                m, n = lm[s["mesh"]], rm[t["mesh"]]
                for field, v, w in zip(
                    ("bounds", "dimensions"), bounds(s, m), bounds(t, n)
                ):
                    numeric(key + "." + field, v, w, p["positionM"])
                if len(m["vertices"]) == len(n["vertices"]):
                    numeric(
                        key + ".worldVertices",
                        [point(s["world"], v) for v in m["vertices"]],
                        [point(t["world"], v) for v in n["vertices"]],
                        p["positionM"],
                    )
        if a["variants"] != b["variants"]:
            mark("geometry", "variants")

    try:
        evidence_hash = digest(observed)
        candidate_hash = digest(candidate)
        for op in approved:
            obj = index(base["scene"]["objects"])[op["objectId"]]
            if (
                set(op) != {"objectId", "slot", "tint"}
                or obj["kind"] != "MESH"
                or type(op["slot"]) is not int
                or not 0 <= op["slot"] < len(obj["materials"])
                or len(op["tint"]) != 3
                or not all(type(c) in (int, float) and 0 <= c <= 1 for c in op["tint"])
            ):
                raise ValueError("not a strict tint")
        if pinned is not None and digest(ref) != pinned:
            raise ValueError("manifest mismatch")
        if digest(expected) != digest(join) or digest(observed) != digest(expected):
            raise ValueError("evidence join")
        x = deepcopy(candidate)
        if not isinstance(x, dict):
            raise ValueError("missing candidate")
        for field, record in [
            ("objects", Object),
            ("meshes", Mesh),
            ("cameras", Camera),
            ("materials", Material),
            ("lights", Light),
            ("variants", Variant),
        ]:
            for row in x["scene"][field]:
                try:
                    record.model_validate_json(encode(row), strict=True)
                except ValueError:
                    raise ValueError("invalid " + field + " evidence") from None
        for node in x["scene"]["objects"]:
            for field in ("local", "world"):
                if len(node[field]) != 16 or any(
                    type(v) not in (float, int) for v in node[field]
                ):
                    raise ValueError("invalid transform")
        for mesh in x["scene"]["meshes"]:
            if any(
                type(v) not in (float, int) for row in mesh["vertices"] for v in row
            ):
                raise ValueError("invalid vertex coordinate")
        fault = x.pop("fault", None)
        if fault not in (None, "DEPENDENCY"):
            raise ValueError("capture withheld: " + str(fault))
        changes = x.pop("overrides", [])
        normalize(x)
        Frame.model_validate_json(encode(x["frame"]), strict=True)
        Environment.model_validate_json(encode(x["scene"]["environment"]), strict=True)
        if x.keys() != base.keys() or any(
            x[k] != base[k] for k in base if k != "scene"
        ):
            raise ValueError("lineage or frame mismatch")
        a, b = base["scene"], x["scene"]
        if (
            b.keys() != a.keys()
            or a["name"] != b["name"]
            or a["warnings"] != b["warnings"]
        ):
            raise ValueError("missing or conflicting scene evidence")
        if any(w["code"] == "UNSUPPORTED" for w in b["warnings"]):
            raise ValueError("unsupported scope")
        if any(o["kind"] == "OPAQUE" for o in b["objects"]):
            raise ValueError("unsupported occurrence")
        if not a["cameras"] or not b["cameras"]:
            mark("camera", "missing camera", "BLOCKED")
        else:
            for section, key in [("cameras", "objectId"), ("objects", "id")]:
                left, right = [
                    index(
                        [
                            o
                            for o in sc[section]
                            if section == "cameras" or o["kind"] == "CAMERA"
                        ],
                        key,
                    )
                    for sc in (a, b)
                ]
                if left.keys() != right.keys():
                    mark("camera", "inventory", "BLOCKED")
                for k in sorted(left.keys() & right.keys()):
                    if left[k].keys() != right[k].keys():
                        mark("camera", "incomplete fields", "BLOCKED")
                    for field in sorted(left[k].keys() & right[k].keys()):
                        if left[k][field] != right[k][field]:
                            mark("camera", k + "." + field)
            if a["activeCamera"] != b["activeCamera"]:
                mark("camera", "activeCamera")
        for field in ("assets", "materials", "lights", "environment"):
            if b[field] != a[field]:
                mark("appearance", field)
        if (
            fault
            or any(v["state"] != "local" or not v.get("sha256") for v in b["assets"])
            or not b["assets"]
            and a["assets"]
        ):
            mark("appearance", "missing dependency", "BLOCKED")
        if digest(changes) != digest(approved):
            mark("appearance", "approval mismatch", "BLOCKED")
        elif changes:
            mark("appearance", "approved tint")
        try:
            geo(a, b)
        except (ValueError, TypeError, KeyError, IndexError, OverflowError) as error:
            mark("geometry", str(error), "BLOCKED")
    except (
        ValueError,
        KeyError,
        TypeError,
        IndexError,
        OverflowError,
        AttributeError,
    ) as error:
        for d in DIMS:
            mark(d, str(error), "BLOCKED")
    return Report(
        version="0.8.1",
        baseline=ref["baseline"],
        manifest=digest(ref),
        profile=digest(p),
        schemaVersion=ref["schemaVersion"],
        importer=p["importer"],
        verifier=BUILD,
        revision=join["revision"],
        candidate=candidate_hash,
        attempt=join["attempt"],
        evidence=evidence_hash,
        comparison=states,
        details=notes,
        maxima=maxima,
        importFidelity="NOT_RUN",
        finalRender="NOT_RUN",
        delivery="BLOCKED",
    ).model_dump(mode="json")
