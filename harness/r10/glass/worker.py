"""CPU-only normal-incidence dielectric slab with opposed unit emitters."""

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
    s.cycles.max_bounces = 12
    s.cycles.glossy_bounces = 12
    s.cycles.transmission_bounces = 12
    s.cycles.min_bounces = 12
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

    def plane(z, flip, kind):
        bpy.ops.mesh.primitive_plane_add(size=2, location=(0, 0, z))
        obj = bpy.context.object
        if flip:
            obj.rotation_euler.x = math.pi
        mat = bpy.data.materials.new(kind)
        mat.use_nodes = True
        obj.data.materials.append(mat)
        tree = mat.node_tree
        tree.nodes.clear()
        node = tree.nodes.new(kind)
        tree.links.new(
            node.outputs[0], tree.nodes.new("ShaderNodeOutputMaterial").inputs[0]
        )
        return node

    for z, color in [(-1, [0, 0, 1, 1]), (4, [1, 0, 0, 1])]:
        lamp = plane(z, z > 0, "ShaderNodeEmission")
        lamp.inputs["Color"].default_value = color
        lamp.inputs["Strength"].default_value = 1
    faces = [
        plane(0, False, "ShaderNodeBsdfGlass"),
        plane(-0.1, True, "ShaderNodeBsdfGlass"),
    ]
    for glass in faces:
        glass.distribution = "GGX"
        glass.inputs["Color"].default_value = (1, 1, 1, 1)
        glass.inputs["Roughness"].default_value = 0
    bpy.ops.object.camera_add(location=(0, 0, 3))
    s.camera = bpy.context.object
    s.camera.data.type = "ORTHO"
    s.camera.data.ortho_scale = cfg["width"]
    top_lamp = lamp
    for case, (ior, top) in cfg["cases"].items():
        top_lamp.inputs["Strength"].default_value = float(top)
        for glass in faces:
            glass.inputs["IOR"].default_value = ior
        s.render.filepath = str(Path(f"{case}.exr").resolve())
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

    def plane(z, flip):
        return dict(
            type="rectangle",
            to_world=T.translate([0, 0, z]) @ T.rotate([1, 0, 0], 180 if flip else 0),
        )

    def emitter(rgb):
        return dict(type="area", radiance=dict(type="rgb", value=rgb))

    for case, (ior, top) in cfg["cases"].items():
        glass = dict(type="dielectric", int_ior=ior, ext_ior=1.0)
        scene = mi.load_dict(
            dict(
                type="scene",
                integrator=dict(type="path", max_depth=13, rr_depth=14),
                top=dict(**plane(4, True), emitter=emitter([float(top), 0, 0])),
                bottom=dict(**plane(-1, False), emitter=emitter([0, 0, 1])),
                front=dict(**plane(0, False), bsdf=glass),
                back=dict(**plane(-0.1, True), bsdf=glass),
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
            )
        )
        image = mi.render(scene, spp=cfg["spp"], seed=cfg["seed"])
        mi.Bitmap(image).convert(
            mi.Bitmap.PixelFormat.RGB, mi.Struct.Type.Float32, False
        ).write(f"{case}.exr")
    return mi.__version__


version = {"cycles": cycles, "mitsuba": mitsuba}[sys.argv[-1]]()
Path("version").write_text(version)
