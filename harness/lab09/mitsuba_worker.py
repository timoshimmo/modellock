"""Render one trusted synthetic lab job in a private scratch directory."""

import json
import math
import os
from pathlib import Path
from time import perf_counter

os.environ["HOME"] = str(Path.cwd())
import drjit as dr
import mitsuba as mi


def box(spec):
    """Flat shaded faces. UVs use the two increasing world axes in metres."""
    vertices, indices, uvs = [], [], []
    for axis in range(3):
        u, v = [k for k in range(3) if k != axis]
        for sign in (-1, 1):
            start = len(vertices) // 3
            for du, dv in [(-1, -1), (1, -1), (1, 1), (-1, 1)]:
                direction = [0, 0, 0]
                direction[axis], direction[u], direction[v] = sign, du, dv
                p = [
                    spec["center"][k] + direction[k] * spec["size"][k] / 2
                    for k in range(3)
                ]
                vertices.extend(p)
                uvs.extend([p[u], 1.0 - p[v]])
            # X cross Z points towards -Y.
            order = [0, 1, 2, 0, 2, 3] if sign == (-1) ** axis else [0, 2, 1, 0, 3, 2]
            indices.extend(start + i for i in order)
    color = {"type": "rgb", "value": spec["color"]}
    if spec["texture"]:
        color = {
            "type": "bitmap",
            "filename": str(Path("texture.png").resolve(strict=True)),
            "raw": False,
            "wrap_mode": "repeat",
            "filter_type": "bilinear",
        }
    material = mi.load_dict(
        {
            "type": "principled",
            "base_color": color,
            "roughness": float(spec["roughness"]),
            "metallic": float(spec["metallic"]),
        }
    )
    mesh = mi.Mesh(spec["id"], 24, 12, has_vertex_texcoords=True)
    mesh.set_bsdf(material)
    mesh.set_id(spec["id"])
    params = mi.traverse(mesh)
    params["vertex_positions"] = mi.Float(vertices)
    params["vertex_texcoords"] = mi.Float(uvs)
    params["faces"] = mi.UInt(indices)
    params.update()
    return mesh


def main():
    start = perf_counter()
    mi.set_variant("llvm_ad_rgb")
    dr.set_thread_count(4)
    job = json.loads(Path("job.json").read_text())
    camera = job["camera"]
    transform = mi.ScalarTransform4f().look_at(
        origin=camera["eye"], target=camera["target"], up=[0, 0, 1]
    )
    spec = {
        "type": "scene",
        "integrator": {"type": "path", "max_depth": 5, "rr_depth": 6},
        "sensor": {
            "type": "perspective",
            "to_world": transform,
            "fov": camera["fov"],
            "fov_axis": "x",
            "sampler": {"type": "independent", "sample_count": job["spp"]},
            "film": {
                "type": "hdrfilm",
                "width": job["width"],
                "height": job["height"],
                "rfilter": {"type": "box"},
                "pixel_format": "rgb",
                "component_format": "float16",
            },
        },
        "environment": {"type": "constant", "radiance": float(job["world"])},
    }
    for i, lamp in enumerate(job["lights"]):
        spec[f"point_{i}"] = {
            "type": "point",
            "position": lamp["position"],
            "intensity": lamp["power"] / (4 * math.pi),
        }
    for item in job["boxes"]:
        if item["id"] in spec:
            raise ValueError("Duplicate or reserved box ID")
        spec[item["id"]] = box(item)
    scene = mi.load_dict(spec, optimize=False)
    sensor = scene.sensors()[0]
    params = mi.traverse(sensor)
    bounds = {s.id(): [list(s.bbox().min), list(s.bbox().max)] for s in scene.shapes()}
    if len(bounds) != len(job["boxes"]) or set(bounds) != {
        s["id"] for s in job["boxes"]
    }:
        raise ValueError("Evaluated object IDs differ from submitted boxes")
    report = dict(
        version=mi.__version__,
        drjit=dr.__version__,
        threads=dr.thread_count(),
        variant=mi.variant(),
        bounds=bounds,
        sensor=sensor.world_transform().matrix.numpy().reshape(4, 4).tolist(),
        fov=float(params["x_fov"][0]),
        max_depth=5,
        denoise=False,
    )
    dr.sync_thread()
    ready = perf_counter()
    image = mi.render(scene, spp=job["spp"], seed=job["seed"])
    dr.eval(image)
    dr.sync_thread()
    rendered = perf_counter()
    mi.Bitmap(image).convert(
        mi.Bitmap.PixelFormat.RGB, mi.Struct.Type.Float16, False
    ).write("raw.exr")
    report.update(
        prep_s=ready - start,
        render_s=rendered - ready,
        write_s=perf_counter() - rendered,
    )
    Path("result.json").write_text(json.dumps(report, allow_nan=False, indent=2) + "\n")


if __name__ == "__main__":
    main()
