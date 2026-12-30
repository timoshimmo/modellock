"""Read all four loaded textures in a local orthographic emission render."""

import hashlib
import sys
import json
from pathlib import Path
import numpy as np
import resource

cfg = json.loads(Path("job.json").read_bytes())
n = cfg["side"]
width = cfg["frame"]


def decoded(rgb):
    if (
        rgb.shape != (n, n, 3)
        or not np.isfinite(rgb).all()
        or rgb.min() < 0
        or rgb.max() > 1
    ):
        raise ValueError("pixel data")
    return hashlib.sha256(np.rint(rgb * 255).astype(np.uint8).tobytes()).hexdigest()


def cycles():
    import bpy

    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.engine = "CYCLES"
    s.cycles.device = "CPU"
    s.cycles.use_adaptive_sampling = s.cycles.use_denoising = False
    s.cycles.samples = cfg["spp"]
    s.cycles.seed = cfg["seed"]
    s.cycles.pixel_filter_type = "BOX"
    s.render.resolution_percentage = 100
    s.render.resolution_x = s.render.resolution_y = width
    s.render.image_settings.file_format = "OPEN_EXR"
    s.render.image_settings.color_mode = "RGB"
    s.render.image_settings.color_depth = "32"
    bpy.ops.object.camera_add(location=(0, 0, 4))
    s.camera = bpy.context.object
    s.camera.data.type = "ORTHO"
    s.camera.data.ortho_scale = 4
    images = []
    for i, position in enumerate(cfg["positions"]):
        bpy.ops.mesh.primitive_plane_add(size=2, location=position)
        mat = bpy.data.materials.new(f"panel{i}")
        mat.use_nodes = True
        bpy.context.object.data.materials.append(mat)
        tree = mat.node_tree
        tree.nodes.clear()
        tex = tree.nodes.new("ShaderNodeTexImage")
        tex.image = bpy.data.images.load(str(Path(f"{i}.png").resolve()))
        tex.image.colorspace_settings.name = "Non-Color"
        tex.extension = "EXTEND"
        tex.interpolation = "Closest"
        output = tree.nodes.new("ShaderNodeEmission")
        tree.links.new(tex.outputs["Color"], output.inputs["Color"])
        tree.links.new(
            output.outputs[0], tree.nodes.new("ShaderNodeOutputMaterial").inputs[0]
        )
        images.append(tex.image)
    s.render.filepath = str(Path("frame.exr").resolve())
    if bpy.ops.render.render(write_still=True) != {"FINISHED"}:
        raise RuntimeError("render")
    hashes = []
    data = np.empty((n, n, 4), np.float32)
    for image in images:
        if list(image.size) != [n, n]:
            raise ValueError("image size")
        image.pixels.foreach_get(data.ravel())
        hashes.append(decoded(data[::-1, :, :3]))
    return bpy.app.version_string, hashes


def mitsuba():
    import mitsuba as mi
    import drjit as dr

    mi.set_variant("llvm_ad_rgb")
    dr.set_thread_count(2)
    T = mi.ScalarTransform4f
    camera = T.look_at(origin=[0, 0, 4], target=[0, 0, 0], up=[0, 1, 0]) @ T.scale(
        [2, 2, 1]
    )
    spec = dict(
        type="scene",
        integrator=dict(type="path", max_depth=1),
        sensor=dict(
            type="orthographic",
            to_world=camera,
            film=dict(
                type="hdrfilm", width=width, height=width, rfilter=dict(type="box")
            ),
        ),
    )
    for i, position in enumerate(cfg["positions"]):
        texture = dict(
            type="bitmap",
            filename=f"{i}.png",
            raw=True,
            filter_type="nearest",
            wrap_mode="clamp",
        )
        spec[f"panel{i}"] = dict(
            type="rectangle",
            to_world=T.translate(position) @ T.scale([1, -1, 1]),
            emitter=dict(type="area", radiance=texture),
        )
    world = mi.load_dict(spec, optimize=False)
    image = mi.render(world, seed=cfg["seed"], spp=cfg["spp"])
    mi.Bitmap(image).convert(
        mi.Bitmap.PixelFormat.RGB, mi.Struct.Type.Float32, False
    ).write("frame.exr")
    params = mi.traverse(world)
    keys = sorted(k for k in params.keys() if k.endswith("radiance.data"))
    if len(keys) != 4:
        raise ValueError(list(params.keys()))
    return mi.__version__, [decoded(params[k].numpy()) for k in keys]


version, hashes = {"cycles": cycles, "mitsuba": mitsuba}[sys.argv[-1]]()
Path("usage").write_text(str(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss))
Path("readback.json").write_text(json.dumps(dict(version=version, decoded=hashes)))
