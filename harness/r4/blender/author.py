"""Generated controls only. Run with lab06/worker.py in an empty directory."""

import json
import sys
from pathlib import Path

import bpy
import io_scene_fbx
from io_scene_fbx import parse_fbx
from mathutils import Vector

EXPORT = dict(
    axis_forward="-Z",
    axis_up="Y",
    apply_unit_scale=True,
    apply_scale_options="FBX_SCALE_UNITS",
    global_scale=1.0,
    use_selection=False,
    use_custom_props=True,
    path_mode="RELATIVE",
    embed_textures=False,
    bake_anim=False,
)
IMPORT = dict(
    use_image_search=False,
    use_custom_props=True,
    use_manual_orientation=False,
    global_scale=1.0,
    use_anim=False,
)
BLEND = str(Path.cwd() / "model.blend")
FBX = str(Path.cwd() / "model.fbx")


def finished(result):
    if result != {"FINISHED"}:
        raise RuntimeError(result)


def build(rich):
    scene = bpy.context.scene
    scene.unit_settings.system = "METRIC"
    for name, centre, size, finish, colour in [
        ("Deck", (2, 1, -0.125), (4, 2, 0.25), "Stone", (0.4, 0.3, 0.2, 1)),
        ("Screen", (1, 1.875, 1.5), (2, 0.25, 3), "Copper", (0.7, 0.2, 0.1, 1)),
    ]:
        bpy.ops.mesh.primitive_cube_add(size=1, location=centre)
        obj = bpy.context.object
        obj.name = name
        obj.scale = size
        obj.data.uv_layers.remove(obj.data.uv_layers.active)
        obj.modifiers.new("Triangles", "TRIANGULATE")
        finished(bpy.ops.object.modifier_apply(modifier="Triangles"))
        if rich:
            mat = bpy.data.materials.new(finish)
            mat.use_nodes = True
            inputs = mat.node_tree.nodes["Principled BSDF"].inputs
            inputs["Base Color"].default_value = colour
            inputs["Metallic"].default_value = float(finish == "Copper")
            inputs["Roughness"].default_value = 0.25
            inputs["Coat Weight"].default_value = 0.5
            obj.data.materials.append(mat)
    if rich:
        for name, pos, lens in [
            ("Alternate", (5, -6, 2), 35),
            ("Primary", (2, -7, 3), 48),
        ]:
            bpy.ops.object.camera_add(location=pos)
            cam = bpy.context.object
            cam.name = name
            cam["view_id"] = "R4-FX02-" + name
            cam.rotation_euler = (
                (Vector((2, 1, 1)) - cam.location).to_track_quat("-Z", "Y").to_euler()
            )
            cam.data.lens = lens
            scene.camera = cam


def snapshot():
    bpy.context.view_layer.update()
    scene = bpy.context.scene
    objects, views, materials = [], {}, {}
    for obj in sorted(scene.objects, key=lambda o: o.name):
        if obj.type == "CAMERA":
            views[obj.name] = dict(
                id=obj.get("view_id"),
                world=[list(row) for row in obj.matrix_world],
                lens=obj.data.lens,
                clip=[obj.data.clip_start, obj.data.clip_end],
                sensor_mm=obj.data.sensor_width,
                projection=obj.data.type,
            )
        elif obj.type == "MESH":
            mat = obj.active_material
            objects.append(
                dict(
                    name=obj.name,
                    material=mat.name if mat else None,
                    vertices=[list(obj.matrix_world @ v.co) for v in obj.data.vertices],
                    faces=[list(p.vertices) for p in obj.data.polygons],
                )
            )
            if mat:
                inputs = mat.node_tree.nodes["Principled BSDF"].inputs
                materials[mat.name] = {
                    "Base Color": list(inputs["Base Color"].default_value),
                    **{
                        key: inputs[key].default_value
                        for key in ("Metallic", "Roughness", "Coat Weight")
                    },
                }
        else:
            raise ValueError(obj.type)
    return (
        dict(
            objects=objects,
            cameras=list(views),
            active=scene.camera.name if scene.camera else None,
        ),
        views,
        materials,
    )


def compare(source, observed, views, recovered, materials, shaders):
    geometry, losses = {}, []
    for a, b in zip(source["objects"], observed["objects"], strict=True):
        name = a["name"]
        if b["name"] != name:
            raise ValueError("Unexpected mesh identity")
        geometry[name] = dict(
            faces_equal=a["faces"] == b["faces"],
            maximum_distance_m=max(
                (Vector(p) - Vector(q)).length
                for p, q in zip(a["vertices"], b["vertices"], strict=True)
            ),
        )
        if not geometry[name]["faces_equal"] or geometry[name]["maximum_distance_m"]:
            losses.append(name + ".geometry")
        if a["material"] != b["material"]:
            losses.append(name + ".assignment")
    for group, actual in [(views, recovered), (materials, shaders)]:
        if group.keys() != actual.keys():
            raise ValueError("Unexpected inventory")
        for name, fields in group.items():
            losses.extend(
                name + "." + key
                for key, value in fields.items()
                if actual[name][key] != value
            )
    if source["active"] != observed["active"]:
        losses.append("active")
    mapping = None
    if source["active"]:
        target = views[source["active"]]["id"]
        candidates = [
            name for name, view in recovered.items() if view["id"] == target and target
        ]
        mapping = dict(
            authored_id=target,
            candidate=candidates[0] if len(candidates) == 1 else None,
            applied=False,
            approval="PENDING",
        )
    return dict(
        observed=observed,
        geometry=geometry,
        source_views=views,
        observed_views=recovered,
        mapping=mapping,
        source_materials=materials,
        observed_materials=shaders,
        losses=losses,
    )


def main(fixture):
    versions = dict(
        blender=bpy.app.version_string,
        io_scene_fbx=list(io_scene_fbx.bl_info["version"]),
    )
    if versions != dict(blender="4.3.2", io_scene_fbx=[5, 12, 5]) or fixture not in (
        "FX01",
        "FX02",
    ):
        raise ValueError("Unreviewed version or fixture")
    if any(Path.cwd().iterdir()):
        raise ValueError("Expected empty working directory")
    finished(bpy.ops.wm.read_factory_settings(use_empty=True))
    build(fixture == "FX02")
    original = snapshot()
    finished(bpy.ops.wm.save_as_mainfile(filepath=BLEND))
    finished(bpy.ops.wm.open_mainfile(filepath=BLEND, load_ui=False, use_scripts=False))
    source, views, materials = snapshot()
    if original != (source, views, materials):
        raise ValueError("Reopened source changed")
    finished(bpy.ops.export_scene.fbx(filepath=FBX, **EXPORT))
    finished(bpy.ops.wm.read_factory_settings(use_empty=True))
    _, versions["binary"] = parse_fbx.parse(FBX)
    if versions["binary"] != 7400:
        raise ValueError("Unexpected FBX variant")
    finished(bpy.ops.import_scene.fbx(filepath=FBX, **IMPORT))
    observed, recovered, shaders = snapshot()
    report = compare(source, observed, views, recovered, materials, shaders)
    report.update(
        fixture=fixture, settings=dict(export=EXPORT, read=IMPORT), versions=versions
    )
    for name, data in [("source", source), ("fbx", report)]:
        Path(name + ".json").write_text(
            json.dumps(data, sort_keys=True, indent=2, allow_nan=False) + "\n"
        )


if __name__ == "__main__":
    main(*sys.argv[sys.argv.index("--") + 1 :])
