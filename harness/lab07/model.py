"""Experimental scene contract. Validation and projection are separate operations."""

from typing import Annotated, Literal
from hashlib import sha256
import json
import numpy as np
from pydantic import BaseModel, ConfigDict, Field, JsonValue, model_validator

Id = Annotated[str, Field(min_length=1)]
Hash = Annotated[str, Field(pattern="^[0-9a-f]{64}$")]
Vec = tuple[float, float, float]
Matrix = Annotated[tuple[float, ...], Field(min_length=16, max_length=16)]


def encode(value):
    return json.dumps(
        value, sort_keys=True, allow_nan=False, separators=(",", ":")
    ).encode()


def digest(value):
    return sha256(encode(value)).hexdigest()


class Record(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, allow_inf_nan=False)


class Project(Record):
    id: Id


class Source(Record):
    sha256: Hash
    format: Literal["IFC4", "FBX7400"]
    fixture: Id
    metadata: dict[str, JsonValue]


class Run(Record):
    id: Id
    adapter: Id
    settings: dict[str, JsonValue]
    eligibility: Literal["BLOCKED"]


class Mesh(Record):
    id: Id
    vertices: tuple[Vec, ...]
    faces: tuple[tuple[int, ...], ...]
    uv: tuple[tuple[tuple[float, float], ...], ...] = ()


class Asset(Record):
    id: Id
    sha256: Hash | None
    state: Literal["missing", "local"]


class Material(Record):
    name: Id
    id: Id
    rgb: Vec | None = None
    roughness: float | None = None
    metallic: float | None = None
    texture: Id | None = None


class Object(Record):
    id: Id
    sourceId: Id
    name: Id
    kind: Literal["GROUP", "STOREY", "MESH", "CAMERA", "LIGHT", "OPAQUE"]
    parent: Id | None
    mesh: Id | None = None
    local: Matrix
    world: Matrix
    visible: bool | None
    materials: tuple[Id, ...] = ()
    faceSlots: tuple[int, ...] = ()
    metadata: dict[str, JsonValue]


class Camera(Record):
    objectId: Id
    name: Id
    type: Literal["PERSP", "ORTHO"]
    lens: float
    sensor_width: float
    clip_start: float
    clip_end: float
    shift_x: float
    shift_y: float
    framing: str | None = None


class Light(Record):
    objectId: Id
    name: Id
    type: Id
    power_W: float
    color: Vec


class Environment(Record):
    rgb: Vec | None


class Variant(Record):
    name: Id
    kind: Literal["layer", "take", "configuration"]
    members: tuple[Id, ...] | None


class WarningRecord(Record):
    code: Id
    message: Id


class Scene(Record):
    name: Id
    objects: tuple[Object, ...]
    meshes: tuple[Mesh, ...]
    materials: tuple[Material, ...]
    assets: tuple[Asset, ...]
    cameras: tuple[Camera, ...]
    activeCamera: Id | None
    lights: tuple[Light, ...]
    environment: Environment
    variants: tuple[Variant, ...]
    warnings: tuple[WarningRecord, ...]

    @model_validator(mode="after")
    def references(self):
        def table(rows, key="id"):
            out = {getattr(x, key): x for x in rows}
            if len(out) != len(rows):
                raise ValueError("identity collision")
            return out

        objects = table(self.objects)
        table(self.objects, "sourceId")
        meshes = table(self.meshes)
        materials = table(self.materials)
        assets = table(self.assets)
        for x in self.meshes:
            if not x.faces or any(
                len(set(f)) < 3 or min(f) < 0 or max(f) >= len(x.vertices)
                for f in x.faces
            ):
                raise ValueError("invalid topology")
            if any(len(layer) != sum(map(len, x.faces)) for layer in x.uv):
                raise ValueError("invalid UV")
        for x in self.objects:
            seen = set()
            node = x
            while node.parent is not None:
                if node.parent not in objects or node.parent in seen:
                    raise ValueError("invalid hierarchy")
                seen.add(node.parent)
                node = objects[node.parent]
            local, world = [np.array(a).reshape(4, 4) for a in (x.local, x.world)]
            for a in (local, world):
                if list(a[3]) != [0, 0, 0, 1] or np.linalg.slogdet(a)[0] == 0:
                    raise ValueError("invalid affine")
            parent = (
                np.array(objects[x.parent].world).reshape(4, 4)
                if x.parent
                else np.eye(4)
            )
            if not np.allclose(parent @ local, world, rtol=1e-13, atol=1e-13):
                raise ValueError("world mismatch")
            if (x.kind == "MESH") != (x.mesh is not None) or (
                x.mesh and x.mesh not in meshes
            ):
                raise ValueError("mesh")
            if not set(x.materials) <= materials.keys():
                raise ValueError("material")
            if x.faceSlots and (
                not x.mesh
                or len(x.faceSlots) != len(meshes[x.mesh].faces)
                or min(x.faceSlots) < 0
                or max(x.faceSlots) >= len(x.materials)
            ):
                raise ValueError("slot")
            if x.kind == "OPAQUE" and not any(
                w.code == "UNSUPPORTED" for w in self.warnings
            ):
                raise ValueError("silent loss")
        for rows, kind in [(self.cameras, "CAMERA"), (self.lights, "LIGHT")]:
            if set(table(rows, "objectId")) != {
                x.id for x in self.objects if x.kind == kind
            }:
                raise ValueError(kind)
        if self.activeCamera and self.activeCamera not in table(
            self.cameras, "objectId"
        ):
            raise ValueError("camera")
        if any(not 0 < c.clip_start < c.clip_end or c.lens <= 0 for c in self.cameras):
            raise ValueError("projection")
        if any(m.texture and m.texture not in assets for m in self.materials):
            raise ValueError("asset")
        if any((a.state == "local") != (a.sha256 is not None) for a in self.assets):
            raise ValueError("asset digest")
        if any(not set(v.members or ()) <= objects.keys() for v in self.variants):
            raise ValueError("variant")
        return self


class Baseline(Record):
    id: Hash
    previous: Hash | None = None


class Frame(Record):
    unit: Literal["m"]
    up: Literal["Z"]
    handedness: Literal["right"]
    origin: Vec
    adapterToWorld: Matrix
    worldToAdapter: Matrix

    @model_validator(mode="after")
    def normalized_lab(self):
        identity = tuple(np.eye(4).flatten())
        if (
            self.adapterToWorld != identity
            or self.worldToAdapter != identity
            or any(self.origin)
        ):
            raise ValueError("expected pre-normalized lab coordinates")
        return self


class Snapshot(Record):
    frame: Frame
    schemaVersion: Literal["0.7.0"]
    project: Project
    source: Source
    run: Run
    scene: Scene
    baseline: Baseline

    @model_validator(mode="after")
    def integrity(self):
        payload = self.model_dump(mode="json")
        b = payload.pop("baseline")
        if digest([payload, b["previous"]]) != b["id"]:
            raise ValueError("snapshot digest")
        return self


def seal(payload, previous=None):
    data = {k: v for k, v in payload.items() if k != "baseline"}
    data["frame"] = Frame.model_validate(data["frame"]).model_dump(mode="json")
    data["scene"] = Scene.model_validate(data["scene"]).model_dump(mode="json")
    data["baseline"] = {"id": digest([data, previous]), "previous": previous}
    return encode(Snapshot.model_validate(data).model_dump(mode="json"))


class Override(Record):
    baseline: Hash
    parent: Hash
    target: Id
    tint: Vec
    approvalRef: Id


def derive(blob, change):
    snap = Snapshot.model_validate_json(blob)
    if change.baseline != snap.baseline.id or change.parent != snap.baseline.id:
        raise ValueError("stale")
    if not any(o.id == change.target and o.mesh for o in snap.scene.objects):
        raise ValueError("target")
    if not all(0 <= c <= 1 for c in change.tint):
        raise ValueError("tint")
    return encode(change.model_dump(mode="json"))
