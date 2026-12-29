"""Headless Blender module, generated control only. Use the actual Bonsai operators."""

import json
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

    builds = (bpy.app.version_string, bonsai.bbim_semver["version"], ifcopenshell.version)
    if builds != ("5.1.0", "0.8.5", "0.8.5"):
        raise RuntimeError(builds)

    source = json.loads(Path("source.json").read_text())
    materials = json.loads(Path("fbx.json").read_text())["source_materials"]
    tool.Project.get_project_props().export_schema = "IFC4"
    finished(bpy.ops.bim.create_project())
    ids = {}
    for spec in source["objects"]:
        name = spec["name"]
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata(spec["vertices"], [], spec["faces"])
        mesh.update()
        obj = bpy.data.objects.new(name, mesh)
        bpy.context.scene.collection.objects.link(obj)
        if spec["material"]:
            mat = bpy.data.materials.new(spec["material"])
            mat.diffuse_color = materials[mat.name]["Base Color"]
            mesh.materials.append(mat)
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
