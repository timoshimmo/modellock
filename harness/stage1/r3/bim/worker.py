"""Synthetic FBX only. Executed by Blender through prototype.jobs.execute."""

from hashlib import sha256
import json
from pathlib import Path
import runpy

import bpy
import io_scene_fbx
from io_scene_fbx import parse_fbx

ROOM = runpy.run_path(
    str(Path(__file__).resolve().parents[4] / "prototype/importer/worker.py")
)
SOURCE = Path("nested.fbx").resolve()
EXPORT = dict(
    axis_forward="-Z",
    axis_up="Y",
    bake_anim=False,
    apply_scale_options="FBX_SCALE_UNITS",
)
IMPORT = dict(
    use_image_search=False,
    use_custom_props=False,
    use_anim=False,
    use_manual_orientation=False,
)


def require(condition):
    if not condition:
        raise ValueError("NESTED_FIXTURE_DRIFT")


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.unit_settings.system = "METRIC"
    return scene


def node(name, data, parent, xyz, angles):
    obj = bpy.data.objects.new(name, data)
    bpy.context.scene.collection.objects.link(obj)
    obj.parent = parent
    obj.location = xyz
    obj.rotation_euler = angles
    return obj


def color(mat):
    socket = mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"]
    require(not socket.is_linked)
    return socket


def author():
    scene = reset()
    site = node("Site", None, None, (11, -3, 1), (0, 0, 0.65))
    bay = node("Bay", None, site, (1, 2, 3), (0.12, -0.2, 0.41))
    bay.scale = (1.25, 0.75, 2)
    mats = []
    for name, rgba in (("Tile", (0.5, 0.25, 0.75, 1)), ("Trim", (0.25, 0.5, 0.125, 1))):
        mat = bpy.data.materials.new(name)
        mat.use_nodes = True
        color(mat).default_value = rgba
        mats.append(mat)
    for i, name in enumerate(("East", "West")):
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata(
            [(x, y, 0) for y in (0, 1) for x in (0, 1, 2)],
            [],
            [(0, 1, 4, 3), (1, 2, 5, 4)],
        )
        mesh.materials.append(mats[i])
        mesh.materials.append(mats[1 - i])
        mesh.polygons[1].material_index = 1
        node(name, mesh, bay, (0, i * 3, 0.5), (0.2, 0.35, 0.1))
    for name, lens in (("Detail", 65), ("Wide", 24)):
        camera = bpy.data.cameras.new(name)
        camera.lens = lens
        scene.camera = node(name, camera, site, (3, -lens / 10, 4), (1, 0, 0.2))
    return scene


def snapshot(scene):
    bpy.context.view_layer.update()
    nodes = {}
    for obj in scene.objects:
        record = nodes[obj.name] = dict(
            type=obj.type,
            parent=obj.parent.name if obj.parent else None,
            local=[list(row) for row in obj.matrix_local],
            world=[list(row) for row in obj.matrix_world],
        )
        data = obj.data
        if obj.type == "CAMERA":
            record.update(
                lensMm=data.lens,
                projection=data.type,
                sensorMm=[data.sensor_width, data.sensor_height],
                clipM=[data.clip_start, data.clip_end],
            )
        elif obj.type == "MESH":
            data.calc_loop_triangles()
            record.update(
                vertices=[list(v.co) for v in data.vertices],
                worldM=[list(obj.matrix_world @ v.co) for v in data.vertices],
                faces=[list(p.vertices) for p in data.polygons],
                faceSlots=[p.material_index for p in data.polygons],
                triangles=[list(t.vertices) for t in data.loop_triangles],
                triangleSlots=[t.material_index for t in data.loop_triangles],
                slots=[m.name for m in data.materials],
                rgba=[list(color(m).default_value) for m in data.materials],
                uv=[layer.name for layer in data.uv_layers],
            )
    return dict(nodes=nodes, active=scene.camera.name if scene.camera else None)


def override(scene):
    east = scene.objects["East"].data.materials
    original = east[0]
    require(original in scene.objects["West"].data.materials[:])
    copy = original.copy()
    color(copy).default_value = (0.125, 0.25, 0.5, 1)
    east[0] = copy
    changed = snapshot(scene)
    east[0] = original
    return changed


def main():
    require(
        bpy.app.version == (4, 3, 2) and io_scene_fbx.bl_info["version"] == (5, 12, 5)
    )
    oracle = snapshot(author())
    require(
        bpy.ops.export_scene.fbx(
            filepath=str(SOURCE), object_types={"EMPTY", "MESH", "CAMERA"}, **EXPORT
        )
        == {"FINISHED"}
    )
    data = SOURCE.read_bytes()
    scene = reset()
    root, version = parse_fbx.parse(str(SOURCE))
    require(version == 7400)
    settings = next(e for e in root.elems if e.id == b"GlobalSettings")
    exchange, coordinates = ROOM["coordinates"](settings, scene)
    records = next(e for e in root.elems if e.id == b"Objects").elems
    require(not any(e.id in (b"Texture", b"Video") for e in records))
    models = [
        [uid, raw.split(b"\x00\x01")[0].decode(), kind.decode()]
        for e in records
        if e.id == b"Model"
        for uid, raw, kind in [e.props]
    ]
    require(bpy.ops.import_scene.fbx(filepath=str(SOURCE), **IMPORT) == {"FINISHED"})
    baseline = snapshot(scene)
    changed = override(scene)
    require(snapshot(scene) == baseline and data == SOURCE.read_bytes())
    report = dict(
        blender=bpy.app.version_string,
        plugin=io_scene_fbx.bl_info["version"],
        fbx=version,
        export=EXPORT,
        importer=IMPORT,
        exchange=exchange,
        coordinates=coordinates,
        sourceSha256=sha256(data).hexdigest(),
        models=models,
        authored=oracle,
        imported=baseline,
        changed=changed,
        restored=True,
    )
    with Path("result.json").open("x") as out:
        json.dump(report, out, allow_nan=False)


main()
