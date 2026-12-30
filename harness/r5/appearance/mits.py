"""Mitsuba synthetic R4 job, read actual geometry, sensor and BSDF parameters."""

import json
import math
from pathlib import Path
import drjit as dr
import mitsuba as mi
import numpy as np

mi.set_variant("llvm_ad_rgb")
dr.set_thread_count(2)
job = json.loads(Path("job.json").read_bytes())
v = job["view"]
axes = np.diag([-1, 1, -1, 1])
spec = dict(
    type="scene",
    integrator=dict(type="path", max_depth=5),
    lamp=dict(type="point", position=[3, -2, 5], intensity=220 / (4 * math.pi)),
    sky=dict(type="constant", radiance=0.35),
    sensor=dict(
        type="perspective",
        to_world=mi.ScalarTransform4f(np.array(v["world"]) @ axes),
        near_clip=v["clip"][0],
        far_clip=v["clip"][1],
        fov=math.degrees(2 * math.atan(v["sensor_mm"] / (2 * v["lens"]))),
        fov_axis="x",
        film=dict(type="hdrfilm", width=320, height=180, rfilter=dict(type="box")),
    ),
)
for o in job["objects"]:
    key = o["name"]
    mesh = mi.Mesh(key, len(o["vertices"]), len(o["faces"]))
    mesh.set_id(key)
    mat = job["materials"][o["material"]]
    shader = mi.load_dict(
        dict(
            type="principled",
            base_color=dict(type="rgb", value=mat["Base Color"][:3]),
            metallic=mat["Metallic"],
            roughness=mat["Roughness"],
            clearcoat=mat["Coat Weight"],
        )
    )
    shader.set_id(o["material"])
    mesh.set_bsdf(shader)
    p = mi.traverse(mesh)
    p["vertex_positions"] = mi.Float(np.ravel(o["vertices"]))
    p["faces"] = mi.UInt(np.ravel(o["faces"]))
    p.update()
    spec[key] = mesh
world = mi.load_dict(spec, optimize=False)
sensor = world.sensors()[0]
sensor.set_id(v["id"])


def capture():
    data = {}
    for shape in world.shapes():
        p = mi.traverse(shape)
        m = mi.traverse(shape.bsdf())
        data[shape.id()] = dict(
            vertices=p["vertex_positions"].numpy().reshape(-1, 3).tolist(),
            faces=p["faces"].numpy().reshape(-1, 3).tolist(),
            material=shape.bsdf().id(),
            rgb=m["base_color.value"].numpy().flatten().tolist(),
            metallic=float(m["metallic.value"][0]),
            roughness=float(m["roughness.value"][0]),
            coat=float(m["clearcoat.value"][0]),
        )
    return dict(
        version=mi.__version__,
        objects=data,
        id=sensor.id(),
        world=(sensor.world_transform().matrix.numpy().reshape(4, 4) @ axes).tolist(),
        horizontal_fov=float(mi.traverse(sensor)["x_fov"][0]),
        clip=[sensor.near_clip(), sensor.far_clip()],
    )


before = capture()
image = mi.render(world, spp=16, seed=101)
mi.Bitmap(image).convert(
    mi.Bitmap.PixelFormat.RGB, mi.Struct.Type.Float16, False
).write("raw.exr")
if capture() != before:
    raise ValueError("readback drift")
Path("capture.json").write_text(json.dumps(before, allow_nan=False))
