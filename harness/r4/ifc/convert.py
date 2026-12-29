"""MODELLOCK R4 lab converter v1. Only the two local Blender box controls."""

import json
import uuid
from pathlib import Path

import ifcopenshell as ifc
import ifcopenshell.geom
import ifcopenshell.util.unit
import ifcopenshell.validate
import numpy as np


def require(ok, detail):
    if not ok:
        raise ValueError(detail)


def guid(kind, name):
    key = f"MODELLOCK/R4/{kind}/{name}"
    return ifc.guid.compress(uuid.uuid5(uuid.NAMESPACE_URL, key).hex)


def build(objects):
    model = ifc.file(schema="IFC4")
    model.header.file_name.name = "model.ifc"
    model.header.file_name.time_stamp = "2000-01-01T00:00:00"
    model.header.file_description.description = ("MODELLOCK R4 synthetic box controls",)
    make = model.create_entity

    def root(kind, name, **kwargs):
        return make(kind, GlobalId=guid(kind, name), Name=name, **kwargs)

    origin = make("IfcAxis2Placement3D", make("IfcCartesianPoint", (0.0, 0.0, 0.0)))
    context = make("IfcGeometricRepresentationContext", None, "Model", 3, 1e-6, origin)
    metre = make("IfcSIUnit", UnitType="LENGTHUNIT", Name="METRE")
    project = root(
        "IfcProject",
        "Controls",
        RepresentationContexts=[context],
        UnitsInContext=make("IfcUnitAssignment", [metre]),
    )
    building = root(
        "IfcBuilding", "Lab", ObjectPlacement=make("IfcLocalPlacement", None, origin)
    )
    root(
        "IfcRelAggregates",
        "Lab scope",
        RelatingObject=project,
        RelatedObjects=[building],
    )
    products = []
    for obj in objects:
        points = make(
            "IfcCartesianPointList3D", np.asarray(obj["vertices"], dtype=float).tolist()
        )
        faces = [[i + 1 for i in face] for face in obj["faces"]]
        item = make("IfcTriangulatedFaceSet", points, None, True, faces)
        body = make("IfcShapeRepresentation", context, "Body", "Tessellation", [item])
        product = root(
            "IfcBuildingElementProxy",
            obj["name"],
            ObjectPlacement=make("IfcLocalPlacement", building.ObjectPlacement, origin),
            Representation=make("IfcProductDefinitionShape", None, None, [body]),
        )
        products.append(product)
        if obj["material"] is not None:
            root(
                "IfcRelAssociatesMaterial",
                obj["name"],
                RelatedObjects=[product],
                RelatingMaterial=make("IfcMaterial", Name=obj["material"]),
            )
    root(
        "IfcRelContainedInSpatialStructure",
        "Controls",
        RelatedElements=products,
        RelatingStructure=building,
    )
    return model


def oriented(vertices, faces):
    """Compare triangles as a multiset, allowing a cyclic start but never reversal."""
    result = []
    for face in faces:
        triangle = tuple(tuple(vertices[i]) for i in face)
        require(len(triangle) == 3, "non-triangle")
        result.append(min(triangle[i:] + triangle[:i] for i in range(3)))
    return sorted(result)


def observe(model, objects):
    log = ifc.validate.json_logger()
    ifc.validate.validate(model, log)
    require(not log.statements, str(log.statements[:1]))
    require(
        model.schema == "IFC4"
        and ifc.util.unit.calculate_unit_scale(model) == 1
        and ifc.util.unit.get_project_unit(model, "LENGTHUNIT").Name == "METRE",
        "units/schema",
    )
    proxies = model.by_type("IfcElement")
    expected = {obj["name"]: obj for obj in objects}
    require(
        len(objects) == len(expected) == len(proxies) == 2
        and {p.Name for p in proxies} == expected.keys(),
        "identity",
    )
    settings = ifc.geom.settings()
    settings.set("use-world-coords", True)
    records = []
    for p in proxies:
        obj = expected[p.Name]
        require(
            p.is_a() == "IfcBuildingElementProxy"
            and p.GlobalId == guid(p.is_a(), p.Name),
            "proxy mapping",
        )
        materials = [
            r.RelatingMaterial.Name
            for r in p.HasAssociations
            if r.is_a("IfcRelAssociatesMaterial")
        ]
        require(
            materials == ([] if obj["material"] is None else [obj["material"]]),
            "material",
        )
        mesh = p.Representation.Representations[0].Items[0]
        require(
            mesh.is_a("IfcTriangulatedFaceSet")
            and mesh.Closed
            and np.array_equal(mesh.CoordIndex, np.array(obj["faces"]) + 1)
            and np.array_equal(mesh.Coordinates.CoordList, obj["vertices"]),
            "encoded mesh",
        )
        shape = ifc.geom.create_shape(settings, p)
        vertices = np.array(shape.geometry.verts).reshape(-1, 3)
        faces = np.array(shape.geometry.faces).reshape(-1, 3)
        require(
            len(vertices) == 8
            and len(faces) == 12
            and oriented(vertices, faces) == oriented(obj["vertices"], obj["faces"]),
            "world mesh",
        )
        records.append(
            dict(
                name=p.Name,
                generated_guid=p.GlobalId,
                materials=materials,
                vertices=len(vertices),
                triangles=len(faces),
                bounds_m=[vertices.min(0).tolist(), vertices.max(0).tolist()],
            )
        )
    return records


def main():
    source = json.loads(Path("source.json").read_text())
    build(source["objects"]).write("model.ifc")
    model = ifc.open("model.ifc")
    records = observe(model, source["objects"])
    result = dict(
        exporter="MODELLOCK R4 converter v1",
        writer_and_reader=ifc.version,
        schema=model.schema,
        units="metres",
        axes="world Z up",
        objects=records,
        geometry="indexed mesh and oriented world triangles exact on controls",
        material_scope="names only",
        omitted_cameras=source["cameras"],
        omitted_active=source["active"],
        compatibility="unreviewed",
        limitations=[
            "synthetic hierarchy and proxy types",
            "placement baked into vertices",
            "IDs derived from object names",
            "no shader or view transfer",
            "no georeferencing",
            "same library writes and reads",
        ],
    )
    Path("ifc.json").write_text(
        json.dumps(result, sort_keys=True, indent=2, allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    main()
