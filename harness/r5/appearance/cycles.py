"""Read back evaluated geometry and shader sockets from the synthetic scene."""

import json
from pathlib import Path
import bpy
from mathutils import Vector


def capture():
    bpy.context.view_layer.update()
    graph = bpy.context.evaluated_depsgraph_get()
    data = {}
    for item in scene.objects:
        if item.type != "MESH":
            continue
        obj = item.evaluated_get(graph)
        mat = obj.active_material
        node = mat.node_tree.nodes["Principled BSDF"]
        data[obj.name] = dict(
            vertices=[list(obj.matrix_world @ v.co) for v in obj.data.vertices],
            faces=[list(f.vertices) for f in obj.data.polygons],
            material=mat.name,
            rgb=list(node.inputs["Base Color"].default_value)[:3],
            metallic=node.inputs["Metallic"].default_value,
            roughness=node.inputs["Roughness"].default_value,
            coat=node.inputs["Coat Weight"].default_value,
        )
    cam = scene.camera.evaluated_get(graph)
    return dict(
        version=bpy.app.version_string,
        objects=data,
        id=cam.name,
        world=[list(row) for row in cam.matrix_world],
        lens=cam.data.lens,
        sensor=cam.data.sensor_width,
        projection=cam.data.type,
        clip=[cam.data.clip_start, cam.data.clip_end],
    )


job = json.loads(Path("job.json").read_bytes())
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
for obj in job["objects"]:
    name = obj["name"]
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(obj["vertices"], [], obj["faces"])
    mesh.update()
    scene.collection.objects.link(bpy.data.objects.new(name, mesh))
    mat = bpy.data.materials.new(obj["material"])
    mat.use_nodes = True
    for key, value in job["materials"][mat.name].items():
        mat.node_tree.nodes["Principled BSDF"].inputs[key].default_value = value
    mesh.materials.append(mat)
v = job["view"]
camera = bpy.data.cameras.new(v["id"])
camera.sensor_fit = "HORIZONTAL"
camera.lens = v["lens"]
camera.sensor_width = v["sensor_mm"]
camera.clip_start, camera.clip_end = v["clip"]
scene.camera = bpy.data.objects.new(v["id"], camera)
scene.collection.objects.link(scene.camera)
scene.camera.location = [r[3] for r in v["world"][:3]]
# Use the R4 fixture's authored look target to avoid matrix decomposition drift.
scene.camera.rotation_euler = (
    (Vector((2, 1, 1)) - scene.camera.location).to_track_quat("-Z", "Y").to_euler()
)
scene.world = bpy.data.worlds.new("Lab")
scene.world.use_nodes = True
scene.world.node_tree.nodes["Background"].inputs[0].default_value = [0.35] * 3 + [1]
lamp = bpy.data.lights.new("Light", "POINT")
lamp.energy = 220
lamp.shadow_soft_size = 0
light = bpy.data.objects.new("Light", lamp)
scene.collection.objects.link(light)
light.location = (3, -2, 5)
scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.samples = 16
scene.cycles.seed = 101
scene.cycles.max_bounces = 4
scene.cycles.use_denoising = False
scene.cycles.use_adaptive_sampling = False
scene.render.resolution_x = 320
scene.render.resolution_y = 180
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "OPEN_EXR"
scene.render.image_settings.color_mode = "RGB"
scene.render.image_settings.color_depth = "16"
scene.render.filepath = str(Path("raw.exr").resolve())
before = capture()
if bpy.ops.render.render(write_still=True) != {"FINISHED"} or capture() != before:
    raise ValueError("render or readback drift")
Path("capture.json").write_text(json.dumps(before, allow_nan=False))
