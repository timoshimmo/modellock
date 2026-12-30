"""R6 synthetic geometry in Cycles."""

from pathlib import Path
import json
import bpy
from math import pi

job = json.loads(Path("job.json").read_bytes())
bpy.ops.wm.read_factory_settings(use_empty=True)
s = bpy.context.scene
for name, mat in job["swatches"].items():
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    tree = m.node_tree
    bsdf = tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = mat["color"] + [1]
    bsdf.inputs["Metallic"].default_value = mat["metallic"]
    bsdf.inputs["Roughness"].default_value = mat["roughness"]
    if mat["texture"]:
        tex = tree.nodes.new("ShaderNodeTexImage")
        tex.image = bpy.data.images.load(str(Path(mat["texture"]).resolve()))
        tex.interpolation = "Closest"
        tex.extension = "EXTEND"
        target = "Base Color" if name == "chart" else "Roughness"
        tex.image.colorspace_settings.name = "sRGB" if name == "chart" else "Non-Color"
        tree.links.new(tex.outputs["Color"], bsdf.inputs[target])
for key, a in job["objects"].items():
    m = bpy.data.meshes.new(key)
    m.from_pydata(a["vertices"], [], a["faces"])
    m.update()
    uv = m.uv_layers.new()
    for loop in m.loops:
        uv.data[loop.index].uv = a["uv"][loop.vertex_index]
    m.materials.append(bpy.data.materials[a["material"]])
    s.collection.objects.link(bpy.data.objects.new(key, m))
lamp = bpy.data.lights.new("Fixture", "POINT")
lamp.energy = job["watts"]
lamp.color = job["light"]
lamp.shadow_soft_size = 0
obj = bpy.data.objects.new("Fixture", lamp)
obj.location = job["lamp"]
s.collection.objects.link(obj)
camera = bpy.data.cameras.new("Primary")
camera.lens = 14
camera.sensor_fit = "HORIZONTAL"
camera.sensor_width = 36
camera.sensor_height = 24
camera.clip_start, camera.clip_end = 0.1, 10
s.camera = bpy.data.objects.new("Primary", camera)
s.collection.objects.link(s.camera)
s.camera.location = job["eye"]
s.camera.rotation_euler = (pi / 2, 0, 0)
s.render.engine = "CYCLES"
s.cycles.device = "CPU"
s.cycles.samples = job["samples"]
s.cycles.max_bounces = 4
s.cycles.use_denoising = False
s.cycles.use_adaptive_sampling = False
s.cycles.pixel_filter_type = "BOX"
s.render.resolution_x, s.render.resolution_y = job["resolution"]
s.render.resolution_percentage = 100
s.render.image_settings.file_format = "OPEN_EXR"
s.render.image_settings.color_mode = "RGB"
s.render.image_settings.color_depth = "16"


def capture():
    bpy.context.view_layer.update()
    graph = bpy.context.evaluated_depsgraph_get()
    shapes = {}
    for item in s.objects:
        if item.type != "MESH":
            continue
        ob = item.evaluated_get(graph)
        mesh = ob.data
        uv = [None] * len(mesh.vertices)
        for loop in mesh.loops:
            uv[loop.vertex_index] = list(mesh.uv_layers.active.data[loop.index].uv)
        shapes[item.name] = dict(
            vertices=[list(ob.matrix_world @ v.co) for v in mesh.vertices],
            faces=[list(f.vertices) for f in mesh.polygons],
            uv=uv,
            material=ob.active_material.name,
        )
    c = s.camera.evaluated_get(graph)
    return dict(
        objects=shapes,
        version=bpy.app.version_string,
        world=[list(r) for r in c.matrix_world],
        clip=[c.data.clip_start, c.data.clip_end],
        fov=c.data.angle_x,
        view=c.name,
    )


before = capture()
for seed in job["seeds"]:
    s.cycles.seed = seed
    s.render.filepath = str(Path(f"{seed}.exr").resolve())
    if bpy.ops.render.render(write_still=True) != {"FINISHED"} or before != capture():
        raise ValueError("render or readback")
Path("capture.json").write_text(json.dumps(before, allow_nan=False))
