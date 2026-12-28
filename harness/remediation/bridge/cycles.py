"""Restricted Blender worker for the generated FX02 control only."""

import json
from pathlib import Path
import sys
import bpy


def capture(scene):
    bpy.context.view_layer.update()
    graph = bpy.context.evaluated_depsgraph_get()
    items = {}
    for original in scene.objects:
        obj = original.evaluated_get(graph)
        key = original["lab_id"]
        if key in items:
            raise ValueError("duplicate")
        row = dict(
            world=[x for v in obj.matrix_world for x in v],
            parent=obj.parent["lab_id"] if obj.parent else None,
        )
        if obj.type == "MESH":
            mesh = obj.to_mesh()
            row.update(
                vertices=[list(v.co) for v in mesh.vertices],
                faces=[list(p.vertices) for p in mesh.polygons],
                slots=[p.material_index for p in mesh.polygons],
                uv=[[list(v.uv) for v in layer.data] for layer in mesh.uv_layers],
                colors=[
                    list(
                        s.material.node_tree.nodes.get("Principled BSDF")
                        .inputs["Base Color"]
                        .default_value
                    )
                    for s in obj.material_slots
                ],
            )
            obj.to_mesh_clear()
        if obj.type == "CAMERA":
            row["camera"] = {
                k: getattr(obj.data, k)
                for k in (
                    "lens",
                    "type",
                    "sensor_width",
                    "clip_start",
                    "clip_end",
                    "shift_x",
                    "shift_y",
                )
            }
        items[key] = row
    return dict(
        items=items, view=scene.camera["lab_id"], version=bpy.app.version_string
    )


mode = sys.argv[-1]
bpy.ops.wm.read_factory_settings(use_empty=True)
if bpy.ops.import_scene.fbx(
    filepath=str(Path("model.fbx").resolve()),
    use_image_search=False,
    use_custom_props=True,
    use_manual_orientation=False,
    global_scale=1.0,
    use_anim=False,
) != {"FINISHED"}:
    raise ValueError("import failed")
scene = bpy.context.scene
scene.camera = bpy.data.objects["View"]
target = bpy.data.objects["UnitA"]
if mode != "plain":
    slot = target.material_slots[0]
    mat = slot.material.copy()
    slot.link = "OBJECT"
    slot.material = mat
    mat.node_tree.nodes.get("Principled BSDF").inputs["Base Color"].default_value = (
        0.2,
        0.4,
        0.6,
        1,
    )
if mode == "shift":
    target.location.x += 0.001
if mode == "lens":
    scene.camera.data.lens += 1
scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.samples = 8
scene.cycles.seed = 101
scene.cycles.use_denoising = False
scene.cycles.use_adaptive_sampling = False
scene.cycles.max_bounces = 4
scene.render.resolution_x = 320
scene.render.resolution_y = 180
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "OPEN_EXR"
scene.render.image_settings.color_mode = "RGB"
scene.render.image_settings.color_depth = "16"
scene.render.filepath = str(Path("raw.exr").resolve())
before = capture(scene)
if bpy.ops.render.render(write_still=True) != {"FINISHED"} or capture(scene) != before:
    raise ValueError("unstable capture")
Path("capture.json").write_text(json.dumps(before, allow_nan=False))
