"""In-memory projections of the two trusted, pinned lab06 FX02 specimens only.

Preload before confinement. The caller authenticates input hashes and enforces
resource limits. These readers neither validate geometry nor grant eligibility.
"""

from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
from math import isfinite
from pathlib import Path

import ifcopenshell

# Import only at startup. wire.records accepts bytes and never runs the CLI.
_spec = spec_from_file_location(
    "lab_r1_camera_wire",
    Path(__file__).resolve().parents[1] / "remediation/camera/wire.py",
)
_wire = module_from_spec(_spec)
_spec.loader.exec_module(_wire)


def parse_ifc(data: bytes) -> dict:
    """IfcObjectDefinition includes spatial ancestors, unlike IfcElement."""
    if not data.startswith(b"ISO-10303-21;") or len(data) > 1 << 20:
        raise ValueError("expected small IFC STEP")
    model = ifcopenshell.file.from_string(data.decode("ascii"))
    if model.schema != "IFC4":
        raise ValueError("expected IFC4")
    (project,) = model.by_type("IfcProject")
    (unit,) = (u for u in project.UnitsInContext.Units if u.UnitType == "LENGTHUNIT")
    if not unit.is_a("IfcSIUnit") or unit.Name != "METRE" or unit.Prefix:
        raise ValueError("expected FX02 length units")
    objects = [
        {"step": obj.id(), "id": obj.GlobalId, "type": obj.is_a(), "name": obj.Name}
        for obj in sorted(model.by_type("IfcObjectDefinition"), key=lambda o: o.id())
    ]
    ids = {o["id"] for o in objects}
    if len(objects) != 6 or len(ids) != 6 or not all(ids):
        raise ValueError("expected six distinct FX02 source IDs")
    return {
        "sha256": sha256(data).hexdigest(),
        "schema": model.schema,
        "units": unit.Name,
        "objects": objects,
    }


def parse_fbx(data: bytes) -> dict:
    """Use scalar wire records, never Blender or camera-name fallback."""
    rows = list(_wire.records(data))

    def unique(kind):
        (row,) = (v for k, _, v in rows if k == kind)
        return row

    def prop(scope, name):
        (value,) = (v[4] for k, _, v in rows if k == scope + ".P" and v[0] == name)
        return value

    model = unique("Model")
    attribute = unique("NodeAttribute")
    links = [v for k, _, v in rows if k == "C" and v[1] == attribute[0]]
    if links != [["OO", attribute[0], model[0]]]:
        raise ValueError("expected unique camera attribute binding")
    near = prop("NodeAttribute", "NearPlane")
    far = prop("NodeAttribute", "FarPlane")
    lens = prop("NodeAttribute", "FocalLength")
    scale = prop("Properties70", "UnitScaleFactor")
    if not all(isfinite(v) and v > 0 for v in (near, far, lens, scale)) or near >= far:
        raise ValueError("invalid camera values")
    return {
        "sha256": sha256(data).hexdigest(),
        "version": 7400,
        "model": model[1].split("\x00")[0],
        "modelId": model[0],
        "attributeId": attribute[0],
        "defaultCamera": prop("Properties70", "DefaultCamera"),
        "unitScaleFactor": scale,
        "nearPlane": near,
        "farPlane": far,
        "focalLength": lens,
    }
