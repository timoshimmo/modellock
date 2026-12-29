"""Observe the lab-generated Bonsai IFC against its source without rewriting it."""

import json
from pathlib import Path

import ifcopenshell as ifc
import ifcopenshell.geom
import ifcopenshell.util.unit
import ifcopenshell.validate
import numpy as np

from convert import oriented, require


def describe(product, obj):
    settings = ifc.geom.settings()
    settings.set("use-world-coords", True)
    settings.set("apply-default-materials", False)
    shape = ifc.geom.create_shape(settings, product)
    mesh = shape.geometry
    vertices = np.array(mesh.verts).reshape(-1, 3)
    faces = np.array(mesh.faces).reshape(-1, 3)
    corners = sorted(map(tuple, vertices))
    require(
        corners == sorted(map(tuple, obj["vertices"]))
        and len(corners) == 8
        and len(faces) == 12,
        "world corners or counts",
    )
    materials = [
        r.RelatingMaterial.Name
        for r in product.HasAssociations
        if r.is_a("IfcRelAssociatesMaterial") and r.RelatingMaterial.is_a("IfcMaterial")
    ]
    authored_styles = []
    for representation in product.Representation.Representations:
        for item in representation.Items:
            for link in item.StyledByItem:
                for style in link.Styles:
                    for layer in style.Styles:
                        if layer.is_a("IfcSurfaceStyleRendering"):
                            rgb = layer.SurfaceColour
                            authored_styles.append(
                                dict(
                                    name=style.Name,
                                    surface_colour=[rgb.Red, rgb.Green, rgb.Blue],
                                    highlight=str(layer.SpecularHighlight),
                                    specular=str(layer.SpecularColour),
                                )
                            )
    styles = []
    for index, style in enumerate(mesh.materials):
        colour = style.diffuse
        styles.append(
            dict(
                kind=style.name.split("-")[0],
                diffuse=[colour.r(), colour.g(), colour.b()],
                triangles=mesh.material_ids.count(index),
            )
        )
    return dict(
        name=product.Name,
        authored_material=obj["material"],
        materials=materials,
        styles=styles,
        surface_styles=authored_styles,
        vertices=len(vertices),
        triangles=len(faces),
        bounds_m=[vertices.min(0).tolist(), vertices.max(0).tolist()],
        oriented_triangles_equal=oriented(vertices, faces)
        == oriented(obj["vertices"], obj["faces"]),
    )


def observe(model, source, metadata):
    log = ifc.validate.json_logger()
    ifc.validate.validate(model, log)
    require(not log.statements, str(log.statements[:1]))
    require(model.schema == "IFC4", "schema")
    require(ifc.util.unit.get_project_unit(model, "LENGTHUNIT"), "missing length unit")
    elements = model.by_type("IfcElement")
    expected = {obj["name"]: obj for obj in source["objects"]}
    require(
        len(elements) == len(source["objects"]) == 2
        and {p.Name for p in elements} == expected.keys() == {"Deck", "Screen"}
        and all(p.is_a("IfcBuildingElementProxy") for p in elements),
        "proxy identity",
    )
    require(
        metadata["schema"] == model.schema
        and model.header.file_name.preprocessor_version
        == "IfcOpenShell " + metadata["writer"]
        and model.header.file_name.originating_system == "Bonsai 0.8.5",
        "writer",
    )
    require(
        len({p.GlobalId for p in elements}) == 2
        and {p.Name: p.GlobalId for p in elements} == metadata["ids"],
        "native IDs",
    )
    records = [
        describe(p, expected[p.Name]) for p in sorted(elements, key=lambda p: p.Name)
    ]
    return dict(
        reader=ifc.version,
        native_ids_match=True,
        schema=model.schema,
        validation_statements=len(log.statements),
        metres_per_unit=ifc.util.unit.calculate_unit_scale(model),
        geometry="eight exact world corners per control, twelve triangles",
        objects=records,
        omitted_cameras=source["cameras"],
        omitted_active=source["active"],
        scope="No view mapping, PBR validation or compatibility decision",
    )


if __name__ == "__main__":
    result = observe(
        ifc.open("native.ifc"),
        json.loads(Path("source.json").read_text()),
        json.loads(Path("ids.json").read_text()),
    )
    Path("native.json").write_text(
        json.dumps(result, sort_keys=True, indent=2, allow_nan=False) + "\n"
    )
