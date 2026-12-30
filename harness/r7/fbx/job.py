"""Only generated R6 specifications, in an empty workspace. Blender 4.3.2."""

import json
from hashlib import sha256
from pathlib import Path
import sys

import bpy
import io_scene_fbx
from io_scene_fbx import parse_fbx
from mathutils import Vector

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[2] / "r6/oracle"
sys.path.insert(0, str(ROOT))

EXPORT = dict(
    axis_forward="-Z",
    axis_up="Y",
    apply_unit_scale=True,
    apply_scale_options="FBX_SCALE_UNITS",
    global_scale=1.0,
    use_custom_props=True,
    bake_anim=False,
)
IMPORT = dict(
    use_image_search=False,
    use_custom_props=True,
    use_manual_orientation=False,
    global_scale=1.0,
    use_anim=False,
)


def require(value):
    if not value:
        raise ValueError("unexpected lab state")


def finished(result):
    require(result == {"FINISHED"})


def linear(c):
    x = c / 255
    return x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4


def shader(name, spec, look, channel):
    from controls import bitmap

    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    inputs = mat.node_tree.nodes["Principled BSDF"].inputs
    inputs["Base Color"].default_value = [linear(c) for c in spec["rgb8"]] + [1]
    inputs["Metallic"].default_value = spec["metallic"]
    inputs["Roughness"].default_value = spec.get("roughness", 0.5)
    if channel:
        path = Path(channel + ".bmp").resolve()
        data = bitmap(channel)
        require(sha256(data).hexdigest() == look["assets"][channel]["sha256"])
        path.write_bytes(data)
        node = mat.node_tree.nodes.new("ShaderNodeTexImage")
        node.image = bpy.data.images.load(str(path))
        if channel == "chart":
            node.image.pack()
        else:
            node.image.colorspace_settings.name = "Non-Color"
        mat.node_tree.links.new(
            node.outputs["Color"],
            inputs["Base Color" if channel == "chart" else "Roughness"],
        )
    return mat


def add(name, data, parent, position):
    o = bpy.data.objects.new(name, data)
    bpy.context.scene.collection.objects.link(o)
    if parent:
        o.parent = bpy.data.objects[parent]
    o.location = position
    o["logical_id"] = name
    return o


def box(name, dims, rich):
    x, y, z = dims
    mesh = bpy.data.meshes.new(name)
    corners = [
        (0, 0, 0),
        (x, 0, 0),
        (x, y, 0),
        (0, y, 0),
        (0, 0, z),
        (x, 0, z),
        (x, y, z),
        (0, y, z),
    ]
    quads = [
        (0, 1, 5, 4),
        (1, 2, 6, 5),
        (2, 3, 7, 6),
        (3, 0, 4, 7),
        (4, 5, 6, 7),
        (0, 3, 2, 1),
    ]
    mesh.from_pydata(
        corners,
        [],
        [(a, b, c) for a, b, c, d in quads] + [(a, c, d) for a, b, c, d in quads],
    )
    mesh.update()
    if rich:
        uv = mesh.uv_layers.new(name="UVMap")
        for poly in mesh.polygons:
            face = quads[poly.index % 6]
            for i in poly.loop_indices:
                corner = face.index(mesh.loops[i].vertex_index)
                uv.data[i].uv = [(0, 0), (1, 0), (1, 1), (0, 1)][corner]
    return mesh


def author(s):
    scene = bpy.context.scene
    scene.unit_settings.system = "METRIC"
    look = s["appearance"]
    mats = {}
    if look:
        for k, v in look["swatches"].items():
            mats[k] = shader(k, v, look, v.get("roughnessMap"))
        mats["chart"] = shader("chart", look["swatches"]["plaster"], look, "chart")
    pts = {k: Vector(v) * 0.001 for k, v in s["points"].items()}
    inv = s["inventory"]
    for k, p in inv["levels"].items():
        add(k, None, None, pts[p])
    for k, v in inv["groups"].items():
        o = add(k, None, v["parent"], (4.5 if v["mirrorX"] else 1.2, 2.5, 0))
        if v["mirrorX"]:
            o.scale.x = -1
    bpy.context.view_layer.update()
    symbols = {}
    for k, v in inv["solids"].items():
        low, high = pts[k + ".min"], pts[k + ".max"]
        key = k if v["symbol"] == "solid" else v["symbol"]
        if key not in symbols:
            mesh = box(key, high - low, bool(look))
            symbols[key] = mesh
            if look:
                mesh.materials.append(mats[look["slots"][k]])
                if k == "rear":
                    mesh.materials.append(mats["chart"])
                    for i in (0, 6):
                        mesh.polygons[i].material_index = 1
        parent = bpy.data.objects[v["parent"]]
        if parent.scale.x < 0:
            low.x = high.x
        add(k, symbols[key], parent.name, parent.matrix_world.inverted() @ low)
    if look:
        scene.render.resolution_x = 900
        scene.render.resolution_y = 600
        cam = s["camera"]["Primary"]
        data = bpy.data.cameras.new("Primary")
        data.lens = cam["lens_mm"]
        data.sensor_width, data.sensor_height = cam["sensor_mm"]
        data.clip_start = cam["near_mm"] / 1000
        data.clip_end = cam["far_mm"] / 1000
        view = add("Primary", data, None, pts["eye"])
        view.rotation_euler = (
            (pts["target"] - pts["eye"]).to_track_quat("-Z", "Y").to_euler()
        )
        scene.camera = view
        light = bpy.data.lights.new("Point", "POINT")
        light.energy = 8
        lamp = add("Lamp", light, None, pts["lamp"])
        lamp["lumens"] = look["light"]["lumens"]
        lamp["kelvin"] = look["light"]["kelvin"]


def capture():
    bpy.context.view_layer.update()
    scene = bpy.context.scene
    meshes = {}
    tree = {}
    views = {}
    lights = {}
    shaders = {}
    for o in sorted(scene.objects, key=lambda o: o.name):
        m = o.matrix_world
        negative = m.to_3x3().determinant() < 0
        tree[o.name] = dict(
            parent=o.parent.name if o.parent else None,
            id=o.get("logical_id"),
            negative=negative,
        )
        if o.type == "MESH":
            mesh = o.data
            faces = [list(p.vertices) for p in mesh.polygons]
            uv = mesh.uv_layers.active
            meshes[o.name] = dict(
                vertices=[list(m @ v.co) for v in mesh.vertices],
                faces=[f[::-1] if negative else f for f in faces],
                slots=[
                    mesh.materials[p.material_index].name if mesh.materials else None
                    for p in mesh.polygons
                ],
                shared=sorted(a.name for a in scene.objects if a.data == mesh),
                chart_uv=[
                    list(uv.data[i].uv)
                    for p in mesh.polygons
                    if mesh.materials[p.material_index].name == "chart"
                    for i in p.loop_indices
                ]
                if uv and mesh.materials
                else [],
            )
            for mat in mesh.materials:
                inputs = mat.node_tree.nodes["Principled BSDF"].inputs
                shaders[mat.name] = {}
                for key in ("Base Color", "Metallic", "Roughness"):
                    inp = inputs[key]
                    if inp.links:
                        img = inp.links[0].from_node.image
                        shaders[mat.name][key] = dict(
                            image=img.name,
                            sha256=sha256(
                                img.packed_file.data
                                if img.packed_file
                                else Path(bpy.path.abspath(img.filepath)).read_bytes()
                            ).hexdigest(),
                            packed=bool(img.packed_file),
                            size=list(img.size),
                            space=img.colorspace_settings.name,
                        )
                    else:
                        shaders[mat.name][key] = (
                            list(inp.default_value)
                            if key == "Base Color"
                            else inp.default_value
                        )
        elif o.type == "CAMERA":
            views[o.name] = dict(
                world=[list(row) for row in m],
                lens=o.data.lens,
                clip=[o.data.clip_start, o.data.clip_end],
                sensor=[o.data.sensor_width, o.data.sensor_height],
            )
        elif o.type == "LIGHT":
            lights[o.name] = dict(
                position=list(m.translation),
                type=o.data.type,
                power=o.data.energy,
                lumens=o.get("lumens"),
                kelvin=o.get("kelvin"),
            )
    return dict(
        meshes=meshes,
        tree=tree,
        views=views,
        active=scene.camera.name if scene.camera else None,
        shaders=shaders,
        lights=lights,
    )


def main(family):
    require(not list(Path.cwd().iterdir()))
    require(
        bpy.app.version_string == "4.3.2"
        and tuple(io_scene_fbx.bl_info["version"]) == (5, 12, 5)
    )
    raw = (ROOT / "evidence.json").read_bytes()
    require(
        sha256(raw).hexdigest()
        == "cdb5ce6d0a37919e598d7ba199aa2f0822a50699550b3e37cc2058c57d119a76"
    )
    finished(bpy.ops.wm.read_factory_settings(use_empty=True))
    author(json.loads(raw)["designs"][family])
    before = capture()
    path = str(Path("control.blend").resolve())
    finished(bpy.ops.wm.save_as_mainfile(filepath=path))
    finished(bpy.ops.wm.open_mainfile(filepath=path, load_ui=False, use_scripts=False))
    require(capture() == before)
    exports = {}
    for mode in ["relative", "embedded"] if family == "FX02" else ["relative"]:
        path = str(Path(mode + ".fbx").resolve())
        options = dict(
            **EXPORT,
            path_mode="COPY" if mode == "embedded" else "RELATIVE",
            embed_textures=mode == "embedded",
        )
        finished(bpy.ops.export_scene.fbx(filepath=path, **options))
        exports[mode] = options
    result = {}
    for mode in exports:
        path = str(Path(mode + ".fbx").resolve())
        finished(bpy.ops.wm.read_factory_settings(use_empty=True))
        require(parse_fbx.parse(path)[1] == 7400)
        finished(bpy.ops.import_scene.fbx(filepath=path, **IMPORT))
        result[mode] = capture()
    output = dict(
        **result.pop("relative"),
        other=result,
        source=before,
        settings=dict(export=exports, read=IMPORT),
        delivery="BLOCKED",
    )
    Path("report.json").write_text(json.dumps(output, allow_nan=False, sort_keys=True))


if __name__ == "__main__":
    main(sys.argv[-1])
