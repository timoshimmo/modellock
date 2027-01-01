"""Read the pinned Atrium 01 asset into world-space metres."""

from hashlib import sha256
from math import degrees
from pathlib import Path
import json
import bpy
import io_scene_fbx
from io_scene_fbx import parse_fbx

ROOT = Path(__file__).resolve().parent


def require(condition):
    if not condition:
        raise ValueError("FBX_ROOM_UNSUPPORTED")


def srgb(linear):
    require(0 <= linear <= 1)
    value = (
        12.92 * linear if linear <= 0.0031308 else 1.055 * linear ** (1 / 2.4) - 0.055
    )
    return f"{round(255 * value):02x}"


def read(obj):
    require(obj.type == "MESH" and obj.matrix_world.to_3x3().determinant() > 0)
    mesh = obj.data
    require(len(mesh.materials) == 1 and len(mesh.polygons) > 0)
    shader = obj.active_material.node_tree.nodes["Principled BSDF"]
    color = shader.inputs["Base Color"]
    require(not color.is_linked and color.default_value[3] == 1)
    mesh.calc_loop_triangles()
    return dict(
        id=obj.name,
        parent=obj.parent.name if obj.parent else None,
        color="#" + "".join(srgb(c) for c in color.default_value[:3]),
        vertices=[list(obj.matrix_world @ v.co) for v in mesh.vertices],
        faces=[list(t.vertices) for t in mesh.loop_triangles],
    )


def inventory(scene, pins, camera):
    # Only parse the checked source in this limited worker. FBX IDs are file-local.
    root, version = parse_fbx.parse("source.fbx")
    records = next(e for e in root.elems if e.id == b"Objects").elems
    settings = next(e for e in root.elems if e.id == b"GlobalSettings")
    props = next(e for e in settings.elems if e.id == b"Properties70").elems
    models = [e.props for e in records if e.id == b"Model"]
    ids = {name.split(b"\x00\x01")[0].decode(): uid for uid, name, _ in models}
    require(
        version == 7400
        and len(set(ids.values())) == len(ids) == len(models)
        and ids.keys() == {o.name for o in scene.objects}
    )
    # This control has no media. Do not silently accept a missing dependency
    # just because Blender failed to create an image.
    require(not any(e.id in (b"Texture", b"Video", b"LayeredTexture") for e in records))
    require(
        not any(
            image.source == "FILE" or image.packed_file for image in bpy.data.images
        )
    )
    objects = {}
    materials = {}
    for obj in scene.objects:
        if obj.type != "MESH":
            continue
        mesh = obj.data
        material = obj.active_material
        require(all(p.material_index == 0 for p in mesh.polygons))
        shader = material.node_tree.nodes["Principled BSDF"]
        channels = {}
        for name in (
            "Base Color",
            "Metallic",
            "Roughness",
            "Alpha",
            "IOR",
            "Emission Color",
            "Emission Strength",
        ):
            socket = shader.inputs[name]
            require(not socket.is_linked)
            value = socket.default_value
            channels[name] = list(value) if socket.type == "RGBA" else value
        materials[material.name] = dict(channels=channels, textures=[])
        objects[obj.name] = dict(
            sourceId=ids[obj.name],
            world=[list(row) for row in obj.matrix_world],
            local=[list(row) for row in obj.matrix_local],
            polygons=len(mesh.polygons),
            material=material.name,
            slot=0,
            uv=[layer.name for layer in mesh.uv_layers],
        )
    return dict(
        schema="fbx-facts/1",
        source=pins["source"],
        baseline=pins["scene"],
        blender=bpy.app.version_string,
        plugin=io_scene_fbx.bl_info["version"],
        fbx=version,
        units=dict(
            system=scene.unit_settings.system, scale=scene.unit_settings.scale_length
        ),
        exchange={
            p.props[0].decode(): p.props[-1]
            for p in props
            if p.props[0] in (b"UpAxis", b"UpAxisSign", b"UnitScaleFactor")
        },
        camera=dict(
            id=camera.name, sourceId=ids[camera.name], active=scene.camera is not None
        ),
        objects=objects,
        materials=materials,
        textures=dict(embedded=[], external=[], missing=[]),
        lights=sorted(o.name for o in scene.objects if o.type == "LIGHT"),
    )


def main():
    require(
        bpy.app.version == (4, 3, 2) and io_scene_fbx.bl_info["version"] == (5, 12, 5)
    )
    file = Path("source.fbx")
    require(file.is_file() and not file.is_symlink() and file.stat().st_size < 250000)
    pins = json.loads((ROOT / "pins.json").read_bytes())
    require(sha256(file.read_bytes()).hexdigest() == pins["source"])
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.unit_settings.system = "METRIC"
    require(
        bpy.ops.import_scene.fbx(
            filepath=str(file.resolve()),
            global_scale=1.0,
            use_image_search=False,
            use_manual_orientation=False,
            use_custom_props=False,
            use_anim=False,
        )
        == {"FINISHED"}
    )
    bpy.context.view_layer.update()
    require(scene.camera is None)  # Export loses active selection on this route.
    (camera,) = [o for o in scene.objects if o.type == "CAMERA"]
    lens = camera.data
    require(
        camera.name == "Interior"
        and not camera.parent
        and lens.type == "PERSP"
        and lens.shift_x == lens.shift_y == 0
    )
    require(not any(o.hide_render or o.modifiers for o in scene.objects))
    objects = [
        read(o)
        for o in sorted(scene.objects, key=lambda o: o.name)
        if o.type != "CAMERA"
    ]
    camera_record = dict(
        id=camera.name,
        matrix=[list(row) for row in camera.matrix_world],
        near=lens.clip_start,
        far=lens.clip_end,
        fov=degrees(lens.angle_x),
    )
    payload = json.dumps(
        dict(objects=objects, cameras=[camera_record]),
        sort_keys=True,
        separators=(",", ":"),
        allow_nan=False,
    )
    require(sha256(payload.encode()).hexdigest() == pins["scene"])
    facts = inventory(scene, pins, camera)
    with Path("facts.json").open("x") as out:
        json.dump(facts, out, sort_keys=True, separators=(",", ":"), allow_nan=False)
    with Path("scene.json").open("x") as out:
        out.write(payload)


if __name__ == "__main__":
    main()
