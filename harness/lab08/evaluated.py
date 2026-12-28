"""Observe an evaluated modifier on one generated object. No rendering."""

from pathlib import Path
import hashlib
import json
import sys
import bpy


def capture():
    mode, key, chart = sys.argv[sys.argv.index("--") + 1 :]
    for name, expected in [("model.fbx", key), ("texture.png", chart)]:
        if hashlib.sha256(Path(name).read_bytes()).hexdigest() != expected:
            raise ValueError("unexpected source")
    if mode not in ["plain", "bevel", "finish"]:
        raise ValueError("unsupported control")
    bpy.ops.wm.read_factory_settings(use_empty=True)
    result = bpy.ops.import_scene.fbx(
        filepath=str(Path("model.fbx").absolute()),
        use_image_search=False,
        use_custom_props=True,
        use_manual_orientation=False,
        global_scale=1.0,
        use_anim=False,
    )
    if result != {"FINISHED"}:
        raise ValueError("import failed")
    target = bpy.data.objects["UnitA"]
    if mode == "bevel":
        bevel = target.modifiers.new("Laboratory bevel", "BEVEL")
        bevel.width = 0.05
        bevel.segments = 2
    if mode == "finish":
        slot = target.material_slots[0]
        material = slot.material.copy()
        slot.link = "OBJECT"
        slot.material = material
        shader = next(
            n for n in material.node_tree.nodes if n.type == "BSDF_PRINCIPLED"
        )
        shader.inputs["Base Color"].default_value = (0.2, 0.4, 0.6, 1)
    bpy.context.view_layer.update()
    graph = bpy.context.evaluated_depsgraph_get()
    items = {}
    for original in bpy.context.scene.objects:
        obj = original.evaluated_get(graph)
        row = {"world": [x for v in obj.matrix_world for x in v]}
        if obj.type == "MESH":
            mesh = obj.to_mesh()
            row.update(
                vertices=[list(v.co) for v in mesh.vertices],
                faces=[list(f.vertices) for f in mesh.polygons],
                slots=[f.material_index for f in mesh.polygons],
            )
            obj.to_mesh_clear()
            row["colors"] = [
                list(
                    next(
                        n
                        for n in s.material.node_tree.nodes
                        if n.type == "BSDF_PRINCIPLED"
                    )
                    .inputs["Base Color"]
                    .default_value
                )
                for s in obj.material_slots
            ]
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
        items[original["lab_id"]] = row
    Path("import.json").write_text(
        json.dumps(
            dict(mode=mode, items=items, app=bpy.app.version_string), allow_nan=False
        )
    )


capture()
