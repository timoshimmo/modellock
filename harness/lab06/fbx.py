"""Blender 4.3.2 lab worker. Only accepts the two generated R07 FBX fixtures."""

import hashlib
import json
from pathlib import Path
import sys

import bpy
import io_scene_fbx
from io_scene_fbx import parse_fbx
from mathutils import Vector


MODEL = Path.cwd() / "model.fbx"
TEXTURE = Path.cwd() / "texture.png"


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def wire_settings():
    root, version = parse_fbx.parse(str(MODEL))
    if version != 7400:
        raise ValueError("Unexpected FBX variant")
    settings = next(section for section in root.elems if section.id == b'GlobalSettings')
    properties = next(section for section in settings.elems if section.id == b'Properties70')
    keys = {b'UpAxis', b'UpAxisSign', b'FrontAxis', b'FrontAxisSign', b'CoordAxis',
            b'CoordAxisSign', b'UnitScaleFactor', b'OriginalUnitScaleFactor'}
    return {entry.props[0].decode(): entry.props[-1] for entry in properties.elems
            if entry.id == b'P' and entry.props[0] in keys}


def make_fixture(rich):
    """Author metres in a right-handed Z-up scene. Factory data is already gone."""
    scene = bpy.context.scene
    scene.unit_settings.system = 'METRIC'
    scene.world = bpy.data.worlds.new("LabSky")
    scene.world.color = (0.15, 0.25, 0.35)
    scene.view_layers[0].name = "AuthorView"
    scene.view_layers.new("AlternateView")

    def place(obj, name, xyz, parent=None):
        obj.name = name
        obj["lab_id"] = "R07-" + name
        obj.parent = parent
        obj.location = xyz
        return obj

    def empty(name, xyz, parent=None):
        obj = bpy.data.objects.new(name, None)
        scene.collection.objects.link(obj)
        return place(obj, name, xyz, parent)

    root = empty("Storey01", (2, -3, 0))
    group = empty("Bay", (1, 2, 0), root)

    def box(name, xyz, dimensions, parent=root):
        bpy.ops.mesh.primitive_cube_add(size=1)
        obj = place(bpy.context.object, name, xyz, parent)
        obj.scale = dimensions
        if not rich:
            obj.data.uv_layers.remove(obj.data.uv_layers.active)
        return obj

    floor = box("Slab", (2, 1.5, -0.1), (4, 3, 0.2))
    left = box("Left", (0.5, 0, 1.5), (1, 0.2, 3))
    right = box("Right", (3, 0, 1.5), (2, 0.2, 3))
    head = box("Lintel", (1.5, 0, 2.65), (1, 0.2, 0.7))
    seat = box("UnitA", (0, 0, 0.45), (0.6, 0.4, 0.9), group)
    twin = bpy.data.objects.new("UnitB", seat.data)
    scene.collection.objects.link(twin)
    place(twin, "UnitB", (1.2, 0, 0.45), group)
    twin.scale = (-0.6, 0.4, 0.9)
    twin.rotation_euler.z = 0.35
    if not rich:
        return

    chart = bpy.data.images.new("Chart", 2, 2)
    chart.pixels[:] = [1, 0, 0, 1, 0, 1, 0, 1, 0, 0, 1, 1, 1, 1, 1, 1]
    chart.filepath_raw = str(TEXTURE)
    chart.file_format = 'PNG'
    chart.save()
    bpy.data.images.remove(chart)
    chart = bpy.data.images.load(str(TEXTURE))

    def material(name, metal, roughness):
        mat = bpy.data.materials.new(name)
        mat.use_nodes = True
        shader = mat.node_tree.nodes.get("Principled BSDF")
        shader.inputs["Metallic"].default_value = metal
        shader.inputs["Roughness"].default_value = roughness
        return mat

    paint = material("Paint", 0, 0.75)
    steel = material("Steel", 1, 0.25)
    tile = material("Tile", 0, 0.5)
    node = tile.node_tree.nodes.new('ShaderNodeTexImage')
    node.image = chart
    shader = tile.node_tree.nodes.get("Principled BSDF")
    tile.node_tree.links.new(node.outputs["Color"], shader.inputs["Base Color"])
    for obj in (left, right, head):
        obj.data.materials.append(paint)
    floor.data.materials.append(tile)
    seat.data.materials.append(paint)
    seat.data.materials.append(steel)
    seat.data.polygons[0].material_index = 1
    bpy.ops.object.light_add(type='POINT')
    light = place(bpy.context.object, "Lamp", (4, -2, 2.6))
    light.data.energy = 80
    bpy.ops.object.camera_add()
    camera = place(bpy.context.object, "View", (7, 4, 3))
    camera.rotation_euler = (Vector((4, -2, 1)) - camera.location).to_track_quat('-Z', 'Y').to_euler()
    camera.data.lens = 42
    scene.camera = camera


def inventory():
    bpy.context.view_layer.update()
    scene = bpy.context.scene
    objects = {}
    meshes = {}
    materials = {}
    for obj in sorted(scene.objects, key=lambda o: o.name):
        world = obj.matrix_world
        record = objects[obj.name] = {
            "lab_id": obj.get("lab_id"), "class": obj.type,
            "parent": obj.parent.name if obj.parent else None,
            "world_matrix": [v for row in world for v in row],
        }
        if obj.type == 'CAMERA':
            camera = obj.data
            record["camera"] = {key: getattr(camera, key) for key in (
                "type", "lens", "sensor_width", "clip_start", "clip_end", "shift_x", "shift_y"
            )}
        elif obj.type == 'LIGHT':
            record["light"] = {"type": obj.data.type, "power_W": obj.data.energy,
                               "color": list(obj.data.color)}
        elif obj.type == 'MESH':
            mesh = obj.data
            meshes.setdefault(mesh.name, []).append(obj.name)
            record["vertices_m"] = [list(world @ v.co) for v in mesh.vertices]
            record["faces"] = [list(p.vertices) for p in mesh.polygons]
            record["slots"] = [m.name if m else None for m in mesh.materials]
            record["face_slots"] = [p.material_index for p in mesh.polygons]
            record["uv"] = [[list(loop.uv) for loop in layer.data] for layer in mesh.uv_layers]
            for mat in mesh.materials:
                if not mat or not mat.use_nodes:
                    continue
                fields = materials[mat.name] = {}
                for shader in mat.node_tree.nodes:
                    if shader.type == 'BSDF_PRINCIPLED':
                        for key in ("Metallic", "Roughness"):
                            fields[key] = shader.inputs[key].default_value
                        fields["base_color_images"] = [
                            {"name": Path(link.from_node.image.filepath).name,
                             "decoded_size": list(link.from_node.image.size)}
                            for link in shader.inputs["Base Color"].links
                            if link.from_node.type == 'TEX_IMAGE' and link.from_node.image
                        ]
    return {"objects": objects, "mesh_users": sorted(meshes.values()), "materials": materials,
            "metres_per_unit": scene.unit_settings.scale_length,
            "world_rgb": list(scene.world.color) if scene.world else None,
            "view_layers": sorted(v.name for v in scene.view_layers),
            "active_camera": scene.camera.name if scene.camera else None}


def compare(report, source):
    """Exact structural observations and residuals, never a tolerance-based verdict."""
    actual = report["inventory"]

    def check(name, expected, observed):
        report["checks"].append(dict(name=name, expected=expected, actual=observed,
                                     match=expected == observed))
        if expected != observed:
            report["losses"].append(name)

    rich = report["fixture"] == "FX02"
    objs = actual["objects"]
    check("object_count", 10 if rich else 8, len(objs))
    check("mesh_instances", 6, sum(o["class"] == "MESH" for o in objs.values()))
    check("linked_pair", True, ["UnitA", "UnitB"] in actual["mesh_users"])
    if rich:
        images = actual["materials"].get("Tile", {}).get("base_color_images", [])
        check("decoded_texture", [[2, 2]], [i["decoded_size"] for i in images])
    if source is None:
        return

    for key in ("mesh_users", "materials", "metres_per_unit", "world_rgb", "view_layers",
                "active_camera"):
        check(key, source[key], actual[key])
    check("object_names", sorted(source["objects"]), sorted(objs))
    for name, ref in source["objects"].items():
        obj = objs.get(name, {})
        for attr, value in ref.items():
            observed = obj.get(attr)
            field = f"{name}.{attr}"
            if attr == "world_matrix" and observed:
                delta = max(abs(a-b) for a, b in zip(value, observed, strict=True))
                report["residuals"][field + ".max_abs"] = delta
            elif attr == "vertices_m" and observed and len(value) == len(observed):
                delta = max((Vector(a)-Vector(b)).length for a, b in zip(value, observed))
                report["residuals"][field + ".max_distance_m"] = delta
            else:
                check(field, value, observed)


def run(mode, fixture):
    if tuple(io_scene_fbx.bl_info["version"]) != (5, 12, 5):
        raise ValueError("Expected bundled FBX I/O 5.12.5")
    if bpy.app.version != (4, 3, 2) or fixture not in ("FX01", "FX02"):
        raise ValueError("Expected Blender 4.3.2 and lab fixture FX01 or FX02")
    if mode not in ("export", "import", "missing"):
        raise ValueError("Unknown lab operation")
    if mode == "missing" and (fixture != "FX02" or TEXTURE.exists()):
        raise ValueError("Missing control requires FX02 without its companion")
    bpy.ops.wm.read_factory_settings(use_empty=True)
    report = {"fixture": fixture, "mode": mode, "checks": [], "losses": [], "residuals": {},
              "warnings": ["Exact differences include representation changes. No approved tolerance.",
                           "Blender Z-up right-handed metres. FBX wire basis not independently validated.",
                           "No embedded maps or linked libraries. View layers only for variant probe."]}
    source = None
    if mode == "export":
        make_fixture(fixture == "FX02")
        report["inventory"] = inventory()
        settings = dict(axis_forward='-Z', axis_up='Y', apply_unit_scale=True, global_scale=1.0,
                        apply_scale_options='FBX_SCALE_UNITS', use_custom_props=True,
                        path_mode='RELATIVE', embed_textures=False, bake_anim=False)
        result = bpy.ops.export_scene.fbx(filepath=str(MODEL), **settings)
    else:
        settings = dict(use_image_search=False, use_custom_props=True,
                        use_manual_orientation=False, global_scale=1.0, use_anim=False)
        original = json.loads(Path("export.json").read_text())
        if original["fixture"] != fixture or original["metadata"]["sha256"] != digest(MODEL):
            raise ValueError("Reference mismatch")
        if mode == "import" and fixture == "FX02" and digest(TEXTURE) != original["metadata"]["texture_sha256"]:
            raise ValueError("Companion mismatch")
        source = original["inventory"]
        result = bpy.ops.import_scene.fbx(filepath=str(MODEL), **settings)
        report["inventory"] = inventory()
    if result != {'FINISHED'}:
        raise RuntimeError(str(result))
    report["settings"] = settings
    report["metadata"] = {
        "blender": bpy.app.version_string, "build": bpy.app.build_hash.decode(),
        "io_scene_fbx": list(io_scene_fbx.bl_info["version"]), "sha256": digest(MODEL),
        "bytes": MODEL.stat().st_size, "global_settings": wire_settings(), "binary_version": 7400,
        "texture_sha256": digest(TEXTURE) if TEXTURE.exists() else None,
    }
    compare(report, source)
    path = Path("export.json" if mode == "export" else "import.json")
    path.write_text(json.dumps(report, sort_keys=True, indent=2, allow_nan=False) + "\n")


if __name__ == "__main__":
    run(*sys.argv[sys.argv.index("--") + 1:])
