"""Build Atrium 01, an original metric interior with no external dependencies."""

from math import cos, pi, sin
from pathlib import Path
import json
import bpy
from mathutils import Vector

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = "METRIC"
scene.render.resolution_x, scene.render.resolution_y = 960, 540
materials = {}


def solid(name, color, vertices, faces, parent=None):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(vertices, [], faces)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    scene.collection.objects.link(obj)
    if parent:
        obj.parent = bpy.data.objects[parent]
    if color not in materials:
        mat = bpy.data.materials.new(color)
        mat.use_nodes = True

        def linear(i):
            c = int(color[i : i + 2], 16) / 255
            return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4

        rgba = (*(linear(i) for i in (0, 2, 4)), 1.0)
        mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = rgba
        mat.diffuse_color = rgba
        materials[color] = mat
    mesh.materials.append(materials[color])


def block(name, color, lo, hi, parent=None):
    x, y, z = lo
    X, Y, Z = hi
    solid(
        name,
        color,
        [
            (x, y, z),
            (X, y, z),
            (X, Y, z),
            (x, Y, z),
            (x, y, Z),
            (X, y, Z),
            (X, Y, Z),
            (x, Y, Z),
        ],
        [
            (3, 2, 1, 0),
            (4, 5, 6, 7),
            (0, 1, 5, 4),
            (1, 2, 6, 5),
            (2, 3, 7, 6),
            (3, 0, 4, 7),
        ],
        parent,
    )


def lathe(name, color, origin, profile, parent=None, axis=(0, 0, 1), n=24):
    rotation = Vector(axis).to_track_quat("Z", "Y").to_matrix()
    vertices = []
    for z, r in profile:
        for j in range(n):
            a = j * 2 * pi / n
            vertices.append(
                Vector(origin) + rotation @ Vector((cos(a) * r, sin(a) * r, z))
            )
    faces = [tuple(reversed(range(n))), tuple(range(len(vertices) - n, len(vertices)))]
    for k in range(len(profile) - 1):
        for i in range(n):
            a = k * n + i
            b = k * n + (i + 1) % n
            faces.append((a, b, b + n, a + n))
    solid(name, color, vertices, faces, parent)


plaster = "f4ebdc"
oak = "b78053"
walnut = "624032"
charcoal = "302b28"
clay = "c36143"
block("Floor", "d6c2a5", (-3.3, -3, -0.15), (3.3, 3.15, 0))
block("Accent", "d7bc94", (-3.2, 3, 0), (3.2, 3.12, 3.4))
block("Ceiling", plaster, (-3.3, -1, 3.4), (3.3, 3.15, 3.52))
block("Return", plaster, (3.2, -1, 0), (3.32, 3, 3.4))
block("Sill", plaster, (-3.32, -1, 0), (-3.2, 3, 0.3))
block("Lintel", plaster, (-3.32, -1, 3.1), (-3.2, 3, 3.4), "Sill")
for name, a, b in (
    ("West pier", -0.99, -0.7),
    ("East pier", 2.55, 3),
    ("Mullion A", 0.34, 0.38),
    ("Mullion B", 1.42, 1.46),
):
    block(name, plaster, (-3.32, a, 0.3), (-3.2, b, 3.1), "Sill")
block("Panelling", walnut, (1.48, 2.96, 0), (3.2, 3, 3.4))
for i in range(17):
    x = 1.5 + i * 0.1
    block(f"Batten {i + 1:02}", oak, (x, 2.9, 0), (x + 0.058, 2.96, 3.4), "Panelling")

# Floating oak sideboard and inset doors.
block("Sideboard", walnut, (-1.51, 2.31, 0.21), (1.92, 2.86, 0.73))
block("Plinth", charcoal, (-1.39, 2.43, 0), (1.8, 2.79, 0.21), "Sideboard")
block("Travertine", plaster, (-1.55, 2.28, 0.73), (1.96, 2.89, 0.79), "Sideboard")
for i in range(6):
    x = -1.5 + 0.57 * i
    block(f"Door {i + 1}", oak, (x, 2.28, 0.22), (x + 0.559, 2.31, 0.72), "Sideboard")
    block(
        f"Pull {i + 1}",
        "e0b269",
        (x + 0.206, 2.26, 0.655),
        (x + 0.353, 2.28, 0.676),
        f"Door {i + 1}",
    )

block("Artwork", walnut, (-1.17, 2.93, 1.17), (0.85, 3, 2.81))
block("Linen", plaster, (-1.14, 2.914, 1.2), (0.82, 2.93, 2.78), "Artwork")
lathe(
    "Sun",
    clay,
    (0.16, 2.914, 2.18),
    [(0, 0.347), (0.018, 0.347)],
    "Artwork",
    (0, -1, 0),
    48,
)
block("Horizon", charcoal, (-0.97, 2.881, 1.71), (0.64, 2.896, 1.75), "Artwork")
block("Ochre", "dca65a", (-0.96, 2.896, 1.39), (-0.57, 2.914, 2.34), "Artwork")
block("Tide", "426463", (-0.41, 2.896, 1.39), (0.64, 2.914, 1.62), "Artwork")

lathe(
    "Stoneware",
    plaster,
    (1.32, 2.58, 0.79),
    [(0, 0.12), (0.19, 0.21), (0.34, 0.19), (0.46, 0.08), (0.59, 0.08)],
    "Sideboard",
)
lathe(
    "Bowl",
    clay,
    (0.79, 2.49, 0.79),
    [(0, 0.1), (0.14, 0.21), (0.146, 0.21), (0.04, 0.095)],
    "Sideboard",
)
for i, color in enumerate(("304545", "e3c49f", "be6e4a")):
    z = 0.79 + 0.055 * i
    block(
        f"Volume {i + 1}",
        color,
        (-1.23 + i * 0.03, 2.37, z),
        (-0.7, 2.7, z + 0.055),
        "Sideboard",
    )
lathe("Rug", "b49b7d", (0.32, 0.44, 0), [(0, 1.61), (0.015, 1.61)], n=48)
lathe(
    "Coffee table",
    walnut,
    (0.53, 0.37, 0.015),
    [(0, 0.25), (0.34, 0.205), (0.35, 0.605), (0.412, 0.605)],
    n=40,
)
lathe(
    "Porcelain",
    plaster,
    (0.49, 0.38, 0.427),
    [(0, 0.093), (0.088, 0.175), (0.094, 0.175), (0.025, 0.088)],
    "Coffee table",
)
lathe("Planter", "aa6249", (-2.17, 2.16, 0), [(0, 0.205), (0.55, 0.319), (0.62, 0.319)])
lathe("Soil", walnut, (-2.17, 2.16, 0.62), [(0, 0.288), (0.01, 0.288)], "Planter")
for i in range(10):
    angle = i * 2.4
    axis = Vector((0.55 * cos(angle), 0.51 * sin(angle), 0.39 + 0.095 * i))
    length = axis.length
    p = Vector((-2.17, 2.16, 0.63))
    lathe(
        f"Stem {i + 1}", "5d6041", p, [(0, 0.014), (length, 0.01)], "Planter", axis, 6
    )
    lathe(
        f"Leaf {i + 1}",
        ["456344", "617d4e", "315238"][i % 3],
        p + axis,
        [(0, 0.012), (0.23, 0.111), (0.39, 0.092), (0.61, 0.004)],
        "Planter",
        axis,
        8,
    )

data = bpy.data.cameras.new("Interior")
data.lens = 38
data.sensor_width = 36
data.clip_start = 0.1
data.clip_end = 100
camera = bpy.data.objects.new("Interior", data)
scene.collection.objects.link(camera)
scene.camera = camera
camera.location = (1, -4, 1.55)
camera.rotation_euler = (
    (Vector((0, 2.5, 1.55)) - camera.location).to_track_quat("-Z", "Y").to_euler()
)
bpy.context.view_layer.update()
Path("design.json").write_text(
    json.dumps(
        dict(
            matrix=[list(r) for r in camera.matrix_world],
            fov=data.angle_x * 180 / pi,
            near=data.clip_start,
            far=data.clip_end,
            objects={
                o.name: dict(
                    parent=o.parent.name if o.parent else None,
                    vertices=[list(v.co) for v in o.data.vertices],
                    color="#" + o.active_material.name,
                )
                for o in scene.objects
                if o.type == "MESH"
            },
        )
    )
)
bpy.ops.export_scene.fbx(
    filepath=str(Path("room.fbx").resolve()),
    axis_forward="-Z",
    axis_up="Y",
    global_scale=1,
    apply_unit_scale=True,
    apply_scale_options="FBX_SCALE_UNITS",
    object_types={"MESH", "CAMERA"},
    bake_anim=False,
    use_mesh_modifiers=False,
)
