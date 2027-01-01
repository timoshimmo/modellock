"""Blender-only worker. Author and inspect fixed synthetic panels in a fresh private cwd."""

from hashlib import sha256
import json
import os
from pathlib import Path

import bpy
import io_scene_fbx
from io_scene_fbx import parse_fbx

UV = [(0, 0), (1, 0), (1, 1), (0, 1)]
PANELS = {"Oak": (1, 0, 0, 1), "Slate": (0, 0, 1, 1)}


def require(condition):
    if not condition:
        raise ValueError("UNEXPECTED_PANEL_IMPORT")


def pixels(name):
    return PANELS[name] + (0, 1, 0, 1) * 2 + PANELS[name]


def author():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    images = {}
    for index, name in enumerate(PANELS):
        bpy.ops.mesh.primitive_plane_add(location=(3 * index, 0, 0))
        obj = bpy.context.object
        obj.name = name
        obj.data.name = name
        layer = obj.data.uv_layers.active
        layer.name = "PanelUV"
        for loop, uv in zip(layer.data, UV, strict=True):
            loop.uv = uv
        material = bpy.data.materials.new(name + " finish")
        material.use_nodes = True
        obj.data.materials.append(material)
        tree = material.node_tree
        node = tree.nodes.new("ShaderNodeTexImage")
        path = Path(name + ".png")
        image = bpy.data.images.new(path.name, width=2, height=2)
        image.pixels[:] = pixels(name)
        image.filepath_raw = str(path.resolve())
        image.file_format = "PNG"
        image.save()
        images[path.name] = path.read_bytes()
        node.image = image
        base = tree.nodes["Principled BSDF"].inputs["Base Color"]
        tree.links.new(node.outputs["Color"], base)
    for variant in ("external", "embedded", "unmapped"):
        if variant == "unmapped":
            layers = bpy.data.objects["Slate"].data.uv_layers
            layers.remove(layers.active)
        packed = variant == "embedded"
        require(
            bpy.ops.export_scene.fbx(
                filepath=str(Path(variant + ".fbx").resolve()),
                object_types={"MESH"},
                axis_forward="-Z",
                axis_up="Y",
                bake_anim=False,
                path_mode="COPY" if packed else "RELATIVE",
                embed_textures=packed,
            )
            == {"FINISHED"}
        )
    # Leave no PNG at the absolute author path during import.
    for name in images:
        Path(name).rename(name + ".original")
    return images


def inspect(folder, variant, supplied, images):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    directory = Path(folder).resolve()
    directory.mkdir()
    for name in supplied:
        (directory / name).write_bytes(images[name])
    source = directory / "panels.fbx"
    data = Path(variant + ".fbx").read_bytes()
    source.write_bytes(data)
    root, version = parse_fbx.parse(str(source))
    records = next(e for e in root.elems if e.id == b"Objects").elems
    for kind in (b"Texture", b"Video"):
        paths = [
            next(p.props[0] for p in e.elems if p.id == b"RelativeFilename")
            for e in records
            if e.id == kind
        ]
        require(sorted(Path(p.decode()).name for p in paths) == sorted(images))
    require(version == 7400)
    require(
        bpy.ops.import_scene.fbx(
            filepath=str(source),
            use_image_search=False,
            use_custom_props=False,
            use_anim=False,
        )
        == {"FINISHED"}
    )
    objects, materials = {}, {}
    textures = {"embedded": [], "external": [], "missing": []}
    scene = bpy.context.scene
    require(sorted(obj.name for obj in scene.objects) == sorted(PANELS))
    for name in PANELS:
        obj = scene.objects[name]
        mesh = obj.data
        require(len(mesh.polygons) == 1 and len(mesh.vertices) == 4)
        (material,) = mesh.materials
        require(mesh.polygons[0].material_index == 0)
        layers = {
            layer.name: [list(loop.uv) for loop in layer.data]
            for layer in mesh.uv_layers
        }
        objects[name] = dict(material=material.name, uv=list(layers), corners=layers)
        base = material.node_tree.nodes["Principled BSDF"].inputs["Base Color"]
        (link,) = base.links
        require(link.from_node.type == "TEX_IMAGE" and link.from_socket.name == "Color")
        image = link.from_node.image
        path = Path(bpy.path.abspath(image.filepath)).resolve()
        require(path.is_relative_to(directory) and path.name == name + ".png")
        materials[material.name] = dict(
            channels={"Base Color": path.name}, textures=[path.name]
        )
        if image.packed_file:
            state = "embedded"
            require(not path.exists() and image.packed_file.data == images[path.name])
        elif path.is_file():
            state = "external"
            require(path.read_bytes() == images[path.name])
        else:
            state = "missing"
        if state != "missing":
            require(tuple(image.size) == (2, 2) and tuple(image.pixels) == pixels(name))
        textures[state].append(path.name)
    require(source.read_bytes() == data)
    return dict(
        fbxSha256=sha256(data).hexdigest(),
        objects=objects,
        materials=materials,
        textures=textures,
    )


def main():
    require(
        bpy.app.version == (4, 3, 2) and io_scene_fbx.bl_info["version"] == (5, 12, 5)
    )
    Path("panels").mkdir()
    os.chdir("panels")
    images = author()
    cases = {
        "complete": ("external", images),
        "oneMissing": ("external", ["Oak.png"]),
        "bothMissing": ("external", []),
        "noSlateUV": ("unmapped", images),
        "packed": ("embedded", []),
    }
    report = dict(
        blender=bpy.app.version_string,
        io_scene_fbx=io_scene_fbx.bl_info["version"],
        fbx=7400,
        pngSha256={name: sha256(data).hexdigest() for name, data in images.items()},
        cases={
            name: inspect(name, variant, supplied, images)
            for name, (variant, supplied) in cases.items()
        },
    )
    with Path("audit.json").open("x") as out:
        json.dump(report, out, allow_nan=False)


main()
