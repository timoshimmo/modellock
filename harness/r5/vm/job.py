"""Guest projection. Only R4 run B synthetic inputs."""

import json
import sys
from hashlib import sha256
from pathlib import Path

sys.path.insert(0, "/")
kind = "ifc" if Path("model.ifc").exists() else "fbx"
path = Path("model." + kind)
key = sha256(path.read_bytes()).hexdigest()
if key != Path("/pin").read_text():
    raise ValueError("generation")

if kind == "ifc":
    import ifcopenshell.geom

    model = ifcopenshell.open(str(path))
    settings = ifcopenshell.geom.settings()
    settings.set("use-world-coords", True)
    data = []
    for p in sorted(model.by_type("IfcElement"), key=lambda x: x.Name):
        shape = ifcopenshell.geom.create_shape(settings, p)
        v = shape.geometry.verts
        faces = shape.geometry.faces
        triangles = []
        for i in range(0, len(faces), 3):
            points = [v[3 * j : 3 * j + 3] for j in faces[i : i + 3]]
            triangles.append(min(points[n:] + points[:n] for n in range(3)))
        data.append([p.Name, p.GlobalId, p.is_a(), sorted(triangles)])
    build = ifcopenshell.version
else:
    import author
    import bpy

    author.finished(bpy.ops.wm.read_factory_settings(use_empty=True))
    author.finished(bpy.ops.import_scene.fbx(filepath=author.FBX, **author.IMPORT))
    data = author.snapshot()
    build = bpy.app.version_string

projection = sha256(
    json.dumps(data, sort_keys=True, allow_nan=False).encode()
).hexdigest()
Path("result.json").write_text(
    json.dumps(dict(source=key, projection=projection, build=build), sort_keys=True)
)
