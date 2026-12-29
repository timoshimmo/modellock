"""Blender guest. Pinned local FX02 and its generated relative chart only."""

from hashlib import sha256
import json
from pathlib import Path


def checked(name, size, digest):
    path = Path(name)
    if (
        path.is_symlink()
        or not path.is_file()
        or path.stat().st_size != size
        or sha256(path.read_bytes()).hexdigest() != digest
    ):
        raise ValueError("fixture mismatch")
    return digest


def main():
    key = checked(
        "model.fbx",
        49964,
        "8ee38e0023dc1965c6850aaaecc369ee75640864798cf01a7b153dfcfedfb76f",
    )
    chart = checked(
        "texture.png",
        183,
        "995ec169510fcccafbb2a95ffc6f71be4afd7a27608a518dd2454cb34b1d7e5f",
    )
    import bpy
    import io_scene_fbx

    if bpy.app.version != (4, 3, 2) or io_scene_fbx.bl_info["version"] != (5, 12, 5):
        raise ValueError("unexpected Blender or FBX build")
    bpy.ops.wm.read_factory_settings(use_empty=True)
    status = bpy.ops.import_scene.fbx(
        filepath=str(Path("model.fbx").resolve()),
        use_image_search=False,
        use_manual_orientation=False,
        global_scale=1.0,
        use_custom_props=True,
        use_anim=False,
    )
    if status != {"FINISHED"}:
        raise RuntimeError("import failed")
    scene = bpy.context.scene
    graph = bpy.context.evaluated_depsgraph_get()
    records = {}
    for obj in scene.objects:
        record = {
            "id": obj.get("lab_id"),
            "type": obj.type,
            "parent": obj.parent.name if obj.parent else None,
        }
        records[obj.name] = record
        if obj.type == "MESH":
            evaluated = obj.evaluated_get(graph)
            mesh = evaluated.data
            coords = list(zip(*(evaluated.matrix_world @ v.co for v in mesh.vertices)))

            def quantize(value):
                return round(value, 5) or 0.0

            uv = [[list(loop.uv) for loop in layer.data] for layer in mesh.uv_layers]
            record.update(
                vertices=len(mesh.vertices),
                faces=len(mesh.polygons),
                bounds_m=[[quantize(f(axis)) for axis in coords] for f in (min, max)],
                slots=[m.name for m in mesh.materials],
                faceSlots=[p.material_index for p in mesh.polygons],
                uvLoops=[len(layer) for layer in uv],
                uvSHA256=sha256(
                    json.dumps(uv, separators=(",", ":"), allow_nan=False).encode()
                ).hexdigest(),
            )
        elif obj.type == "CAMERA":
            cam = obj.data
            record.update(
                lens_mm=cam.lens,
                clip_m=[cam.clip_start, cam.clip_end],
                eye_m=[round(v, 5) for v in obj.matrix_world.translation],
                projection=cam.type,
            )
        elif obj.type == "LIGHT":
            record.update(kind=obj.data.type, power=obj.data.energy)
    mats = {}
    for mat in bpy.data.materials:
        if not mat.users or not mat.use_nodes:
            continue
        shader = mat.node_tree.nodes["Principled BSDF"]
        fields = mats[mat.name] = {
            k: shader.inputs[k].default_value for k in ("Metallic", "Roughness")
        }
        for link in shader.inputs["Base Color"].links:
            image = link.from_node.image
            path = Path(bpy.path.abspath(image.filepath)).resolve()
            if path != Path("texture.png").resolve():
                raise ValueError("unexpected texture reference")
            fields.update(
                texture=path.name, size=list(image.size), samples=len(image.pixels)
            )
    result = dict(
        sha256=key,
        textureSHA256=chart,
        engine=bpy.app.version_string,
        adapter=io_scene_fbx.bl_info["version"],
        objects=records,
        materials=mats,
        shared=scene.objects["UnitA"].data == scene.objects["UnitB"].data,
        activeCamera=scene.camera.name if scene.camera else None,
        layers=sorted(v.name for v in scene.view_layers),
        world=bool(scene.world),
        eligibility="BLOCKED",
    )
    payload = json.dumps(
        result, sort_keys=True, separators=(",", ":"), allow_nan=False
    ).encode()
    if len(payload) >= 4096:
        raise ValueError("report size")
    with Path("result.json").open("xb") as out:
        out.write(payload)


if __name__ == "__main__":
    main()
