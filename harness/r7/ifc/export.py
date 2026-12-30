"""Headless Blender module, generated control only. Use the actual Bonsai operators."""

import json
import sys
from spec import design, vertices, FACES, swatch
from pathlib import Path
import bpy
import addon_utils
import _bpy_restrict_state as restricted


def finished(result):
    if result != {"FINISHED"}:
        raise RuntimeError(result)


def main():
    # The standalone bpy module caches context. Mirror Blender registration
    # restrictions so Bonsai defers preference access until registration.
    original = bpy.context
    try:
        bpy.context = restricted._context_restrict
        if not addon_utils.enable("bonsai", default_set=True):
            raise RuntimeError("Bonsai unavailable")
    finally:
        bpy.context = original
    import bonsai.tool as tool
    import ifcopenshell
    import bonsai

    builds = (
        bpy.app.version_string,
        bonsai.bbim_semver["version"],
        ifcopenshell.version,
    )
    if builds != ("5.1.0", "0.8.5", "0.8.5"):
        raise RuntimeError(builds)

    d = design(sys.argv[1])
    tool.Project.get_project_props().export_schema = "IFC4"
    finished(bpy.ops.bim.create_project())
    materials = {}
    for key, values in d["appearance"].get("swatches", {}).items():
        mat = bpy.data.materials.new(key)
        mat.diffuse_color = swatch(values["rgb8"]) + [1.0]
        materials[key] = mat
    ids = {}
    for name in sorted(d["inventory"]["solids"]):
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata(vertices(d, name), [], FACES)
        mesh.update()
        obj = bpy.data.objects.new(name, mesh)
        bpy.context.scene.collection.objects.link(obj)
        if materials:
            mesh.materials.append(materials[d["appearance"]["slots"][name]])
        bpy.context.view_layer.objects.active = obj
        obj.select_set(True)
        bpy.context.view_layer.update()
        finished(
            bpy.ops.bim.assign_class(obj=name, ifc_class="IfcBuildingElementProxy")
        )
        ids[name] = tool.Ifc.get_entity(obj).GlobalId
        obj.select_set(False)
    finished(bpy.ops.bim.save_project(filepath=str(Path("native.ifc").resolve())))
    Path("ids.json").write_text(
        json.dumps(
            dict(
                ids=ids,
                blender=bpy.app.version_string,
                writer=ifcopenshell.version,
                schema=tool.Ifc.get().schema,
            ),
            sort_keys=True,
        )
    )


if __name__ == "__main__":
    main()
