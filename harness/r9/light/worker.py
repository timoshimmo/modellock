"""CPU-only diffuse plane viewed normally at a fixed orthographic scale."""

import json
import math
from pathlib import Path
import sys

cfg = json.loads(Path("config.json").read_bytes())


def cycles():
    import bpy

    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.engine = "CYCLES"
    s.cycles.device = "CPU"
    s.cycles.max_bounces = 1
    s.cycles.use_denoising = False
    s.cycles.use_adaptive_sampling = False
    s.cycles.samples = cfg["spp"]
    s.cycles.seed = cfg["seed"]
    s.cycles.pixel_filter_type = "BOX"
    s.render.resolution_x = s.render.resolution_y = cfg["size"]
    s.render.resolution_percentage = 100
    s.render.image_settings.file_format = "OPEN_EXR"
    s.render.image_settings.color_mode = "RGB"
    s.render.image_settings.color_depth = "32"
    bpy.ops.mesh.primitive_plane_add(size=2)
    mat = bpy.data.materials.new("Lambert")
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    nodes.clear()
    bsdf = nodes.new("ShaderNodeBsdfDiffuse")
    bsdf.inputs["Color"].default_value = [cfg["rho"]] * 3 + [1]
    bsdf.inputs["Roughness"].default_value = 0
    mat.node_tree.links.new(
        bsdf.outputs[0], nodes.new("ShaderNodeOutputMaterial").inputs[0]
    )
    bpy.context.object.data.materials.append(mat)
    bpy.ops.object.camera_add(location=(0, 0, 3))
    s.camera = bpy.context.object
    s.camera.data.type = "ORTHO"
    s.camera.data.ortho_scale = cfg["width"]
    bpy.ops.object.light_add(type="POINT")
    lamp = bpy.context.object
    lamp.data.color = cfg["rgb"]
    lamp.data.energy = cfg["watts"]
    lamp.data.shadow_soft_size = 0
    for distance in cfg["distances"]:
        lamp.location.z = distance
        s.render.filepath = str(Path(f"{distance}.exr").resolve())
        if bpy.ops.render.render(write_still=True) != {"FINISHED"}:
            raise RuntimeError("render")
    return bpy.app.version_string


def mitsuba():
    import mitsuba as mi
    import drjit as dr

    mi.set_variant("llvm_ad_rgb")
    dr.set_thread_count(2)
    T = mi.ScalarTransform4f
    camera = T.look_at(origin=[0, 0, 3], target=[0, 0, 0], up=[0, 1, 0]) @ T.scale(
        [cfg["width"] / 2, cfg["width"] / 2, 1]
    )
    for distance in cfg["distances"]:
        scene = mi.load_dict(
            dict(
                type="scene",
                integrator=dict(type="path", max_depth=2),
                lamp=dict(
                    type="point",
                    position=[0, 0, distance],
                    intensity=dict(
                        type="rgb",
                        value=[x * cfg["watts"] / (4 * math.pi) for x in cfg["rgb"]],
                    ),
                ),
                sensor=dict(
                    type="orthographic",
                    to_world=camera,
                    film=dict(
                        type="hdrfilm",
                        width=cfg["size"],
                        height=cfg["size"],
                        rfilter=dict(type="box"),
                    ),
                ),
                plane=dict(
                    type="rectangle", bsdf=dict(type="diffuse", reflectance=cfg["rho"])
                ),
            )
        )
        image = mi.render(scene, spp=cfg["spp"], seed=cfg["seed"])
        mi.Bitmap(image).convert(
            mi.Bitmap.PixelFormat.RGB, mi.Struct.Type.Float32, False
        ).write(f"{distance}.exr")
    return mi.__version__


version = {"cycles": cycles, "mitsuba": mitsuba}[sys.argv[-1]]()
Path("version").write_text(version)
