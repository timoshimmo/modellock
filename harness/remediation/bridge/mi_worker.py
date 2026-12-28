"""FX02 only. Preserve corner UVs and split the imported mesh by material slot."""

import json
import math
from pathlib import Path
import sys

import drjit as dr
import mitsuba as mi
import numpy as np

mi.set_variant("llvm_ad_rgb")
dr.set_thread_count(2)
scene = json.loads(Path("baseline.json").read_bytes())["scene"]
objects = {o["sourceId"]: o for o in scene["objects"]}
camera = scene["cameras"][0]
pose = np.array(objects["R07-View"]["world"]).reshape(4, 4) @ np.diag([-1, 1, -1, 1])
spec = {
    "type": "scene",
    "integrator": {"type": "path", "max_depth": 5},
    "sensor": {
        "type": "perspective",
        "to_world": mi.ScalarTransform4f(pose),
        "near_clip": camera["clip_start"],
        "far_clip": camera["clip_end"],
        "fov": math.degrees(
            2 * math.atan(camera["sensor_width"] / (2 * camera["lens"]))
        ),
        "fov_axis": "x",
        "film": {
            "type": "hdrfilm",
            "width": 320,
            "height": 180,
            "rfilter": {"type": "box"},
        },
    },
    "lamp": {
        "type": "point",
        "position": objects["R07-Lamp"]["world"][3:12:4],
        "intensity": 80 / (4 * math.pi),
    },
}
for key, o in objects.items():
    if not o["mesh"]:
        continue
    m = next(m for m in scene["meshes"] if m["id"] == o["mesh"])
    for slot, material in enumerate(o["materials"]):
        vertices, uv, triangles = [], [], []
        for i, face in enumerate(m["faces"]):
            if o["faceSlots"][i] != slot:
                continue
            start = len(vertices) // 3
            for j, v in enumerate(face):
                vertices.extend(
                    (np.array(o["world"]).reshape(4, 4) @ [*m["vertices"][v], 1])[:3]
                )
                u, t = m["uv"][0][4 * i + j]
                uv.extend([u, 1 - t])
            triangles.extend(start + n for n in (0, 1, 2, 0, 2, 3))
        name = f"{key}_{slot}"
        mesh = mi.Mesh(
            name, len(vertices) // 3, len(triangles) // 3, has_vertex_texcoords=True
        )
        mesh.set_id(name)
        mat = next(x for x in scene["materials"] if x["id"] == material)
        tint = sys.argv[-1] == "finish" and key == "R07-UnitA" and slot == 0
        color = {"type": "rgb", "value": [0.2, 0.4, 0.6] if tint else [0.8] * 3}
        if mat["texture"]:
            color = {"type": "bitmap", "filename": str(Path("texture.png").resolve())}
        mesh.set_bsdf(
            mi.load_dict(
                {
                    "type": "principled",
                    "base_color": color,
                    "metallic": mat["metallic"],
                    "roughness": mat["roughness"],
                }
            )
        )
        p = mi.traverse(mesh)
        p["vertex_positions"] = mi.Float(vertices)
        p["vertex_texcoords"] = mi.Float(uv)
        p["faces"] = mi.UInt(triangles)
        p.update()
        spec[name] = mesh
world = mi.load_dict(spec, optimize=False)
sensor = world.sensors()[0]
params = mi.traverse(sensor)
items = {}
for shape in world.shapes():
    p = mi.traverse(shape)
    items[shape.id()] = {
        k: p[k].numpy().tolist()
        for k in ("vertex_positions", "vertex_texcoords", "faces")
    }
capture = dict(
    items=items,
    pose=sensor.world_transform().matrix.numpy().reshape(4, 4).tolist(),
    fov=float(params["x_fov"][0]),
    near=sensor.near_clip(),
    far=sensor.far_clip(),
    version=mi.__version__,
)
image = mi.render(world, spp=8, seed=101)
mi.Bitmap(image).convert(
    mi.Bitmap.PixelFormat.RGB, mi.Struct.Type.Float16, False
).write("raw.exr")
Path("capture.json").write_text(json.dumps(capture, allow_nan=False))
