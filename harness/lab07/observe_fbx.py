import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import base_fbx as api

original = api.inventory


def observe():
    data = original()
    for name, row in data["objects"].items():
        obj = api.bpy.data.objects[name]
        row["visible"] = not obj.hide_render
        if obj.type == "MESH":
            row["vertices"] = [list(v.co) for v in obj.data.vertices]
    return data


author = api.make_fixture


def equivalent(rich):
    # FX01-Pair uses the two shared boxes as counterparts of the IFC
    # control solids. Author centre pivots rather than IFC base pivots.
    import math

    author(rich)
    for name, x, angle in [("UnitA", 3, 0), ("UnitB", 5, math.pi / 2)]:
        obj = api.bpy.data.objects[name]
        obj.parent = None
        obj.location = (x, 5, 1.4)
        obj.scale = (1.2, 0.5, 0.8)
        obj.rotation_euler = (0, 0, angle)


if Path(__file__).with_name("paired").exists():
    api.make_fixture = equivalent

api.inventory = observe
api.run(*sys.argv[sys.argv.index("--") + 1 :])
