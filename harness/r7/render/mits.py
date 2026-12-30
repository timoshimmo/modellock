"""R6 synthetic geometry in Mitsuba."""

import json
import math
from pathlib import Path
import drjit as dr
import mitsuba as mi
import numpy as np

mi.set_variant("llvm_ad_rgb")
dr.set_thread_count(2)
job = json.loads(Path("job.json").read_bytes())
T = mi.ScalarTransform4f
spec = dict(
    type="scene",
    integrator=dict(type="path", max_depth=5),
    lamp=dict(
        type="point",
        position=job["lamp"],
        intensity=dict(
            type="rgb", value=[x * job["watts"] / (4 * math.pi) for x in job["light"]]
        ),
    ),
    sensor=dict(
        type="perspective",
        to_world=T.look_at(origin=job["eye"], target=job["target"], up=[0, 0, 1]),
        near_clip=0.1,
        far_clip=10,
        fov=math.degrees(2 * math.atan(18 / 14)),
        fov_axis="x",
        film=dict(
            type="hdrfilm",
            width=job["resolution"][0],
            height=job["resolution"][1],
            rfilter=dict(type="box"),
        ),
    ),
)
for key, a in job["objects"].items():
    m = mi.Mesh(key, len(a["vertices"]), len(a["faces"]), has_vertex_texcoords=True)
    m.set_id(key)
    mat = job["swatches"][a["material"]]
    shader = dict(
        type="principled",
        base_color=dict(type="rgb", value=mat["color"]),
        roughness=mat["roughness"],
        metallic=mat["metallic"],
    )
    if mat["texture"]:
        chart = a["material"] == "chart"
        shader["base_color" if chart else "roughness"] = dict(
            type="bitmap",
            filename=mat["texture"],
            raw=not chart,
            filter_type="nearest",
            wrap_mode="clamp",
        )
    bsdf = mi.load_dict(shader)
    bsdf.set_id(a["material"])
    m.set_bsdf(bsdf)
    params = mi.traverse(m)
    params["vertex_positions"] = mi.Float(np.ravel(a["vertices"]))
    params["vertex_texcoords"] = mi.Float(np.ravel([[u, 1 - v] for u, v in a["uv"]]))
    params["faces"] = mi.UInt(np.ravel(a["faces"]))
    params.update()
    spec[key] = m
world = mi.load_dict(spec, optimize=False)
sensor = world.sensors()[0]
sensor.set_id("Primary")


def capture():
    shapes = {}
    for m in world.shapes():
        p = mi.traverse(m)
        uv = p["vertex_texcoords"].numpy().reshape(-1, 2)
        shapes[m.id()] = dict(
            vertices=p["vertex_positions"].numpy().reshape(-1, 3).tolist(),
            faces=p["faces"].numpy().reshape(-1, 3).tolist(),
            uv=[[float(u), 1 - float(v)] for u, v in uv],
            material=m.bsdf().id(),
        )
    return dict(
        objects=shapes,
        version=mi.__version__,
        world=(
            sensor.world_transform().matrix.numpy().reshape(4, 4)
            @ np.diag([-1, 1, -1, 1])
        ).tolist(),
        clip=[sensor.near_clip(), sensor.far_clip()],
        fov=math.radians(float(mi.traverse(sensor)["x_fov"][0])),
        view=sensor.id(),
    )


before = capture()
for seed in job["seeds"]:
    image = mi.render(world, spp=job["samples"], seed=seed)
    mi.Bitmap(image).convert(
        mi.Bitmap.PixelFormat.RGB, mi.Struct.Type.Float16, False
    ).write(f"{seed}.exr")
    if before != capture():
        raise ValueError("readback drift")
Path("capture.json").write_text(json.dumps(before, allow_nan=False))
