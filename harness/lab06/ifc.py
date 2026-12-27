"""Round-trip only our own deterministic IFC4 controls. Never accept other bytes."""
import argparse
import hashlib
import json
import uuid
from pathlib import Path

import ifcopenshell as ifc
import ifcopenshell.geom
import ifcopenshell.validate
import ifcopenshell.util.placement as placement
import ifcopenshell.util.unit as unit
import numpy as np


def guid(fixture, label):
    return ifc.guid.compress(uuid.uuid5(uuid.NAMESPACE_URL, f"MODELLOCK/LAB/{fixture}/{label}").hex)


def generate(fixture):
    model = ifc.file(schema="IFC4")
    model.header.file_name.name = "model.ifc"
    model.header.file_name.time_stamp = "2000-01-01T00:00:00"
    model.header.file_description.description = ("Synthetic MODELLOCK lab geometry",)
    make = model.create_entity
    factor = 1000.0 if fixture == "FX01" else 1.0
    length = make("IfcSIUnit", UnitType="LENGTHUNIT", Name="METRE",
                  Prefix="MILLI" if factor == 1000 else None)

    def root(kind, label, **kwargs):
        return make(kind, GlobalId=guid(fixture, label), Name=label, **kwargs)

    def point(x, y, z):
        return make("IfcCartesianPoint", (factor*x, factor*y, factor*z))

    up = make("IfcDirection", (0., 0., 1.))
    east = make("IfcDirection", (1., 0., 0.))
    north = make("IfcDirection", (0., 1., 0.))
    origin = make("IfcAxis2Placement3D", point(0, 0, 0), up, east)
    context = make("IfcGeometricRepresentationContext", None, "Model", 3, 1e-6, origin)
    project = root("IfcProject", fixture, RepresentationContexts=[context],
                   UnitsInContext=make("IfcUnitAssignment", [length]))
    building = root("IfcBuilding", "House", ObjectPlacement=make("IfcLocalPlacement", None, origin))
    offset = make("IfcAxis2Placement3D", point(3, 5, 1), up, east)
    storey = root("IfcBuildingStorey", "Level 01",
                  ObjectPlacement=make("IfcLocalPlacement", building.ObjectPlacement, offset))
    for parent, child in [(project, building), (building, storey)]:
        root("IfcRelAggregates", "Parent of " + child.Name,
             RelatingObject=parent, RelatedObjects=[child])

    def box(width, depth, height):
        profile = make("IfcRectangleProfileDef", "AREA", None, None, width*factor, depth*factor)
        return make("IfcExtrudedAreaSolid", profile, origin, up, height*factor)

    def body(kind, item):
        return make("IfcShapeRepresentation", context, "Body", kind, [item])

    def product(kind, label, position, axis, shape):
        local = make("IfcAxis2Placement3D", point(*position), up, axis)
        return root(kind, label,
                    ObjectPlacement=make("IfcLocalPlacement", storey.ObjectPlacement, local),
                    Representation=make("IfcProductDefinitionShape", None, None, [shape]))

    solid = box(1.2, .5, .8)
    mapped = make("IfcRepresentationMap", origin, body("SweptSolid", solid))
    elements = []
    for name, x, axis in [("Bench A", 0, east), ("Bench B", 2, north)]:
        transform = make("IfcCartesianTransformationOperator3D", LocalOrigin=point(0, 0, 0))
        instance = make("IfcMappedItem", mapped, transform)
        elements.append(product("IfcFurniture", name, (x, 0, 0), axis,
                                body("MappedRepresentation", instance)))
    if fixture == "FX02":
        finish = make("IfcMaterial", Name="Ash")
        root("IfcRelAssociatesMaterial", "Finish", RelatedObjects=list(elements), RelatingMaterial=finish)
        rgb = make("IfcColourRgb", None, .7, .5, .3)
        shading = make("IfcSurfaceStyleShading", rgb, 0.)
        style = make("IfcSurfaceStyle", "Ash swatch", "BOTH", [shading])
        make("IfcStyledItem", solid, [style], None)
        elements.append(product("IfcLightFixture", "Pendant", (1, 0, 2), east,
                                body("SweptSolid", box(.2, .2, .1))))
    root("IfcRelContainedInSpatialStructure", "Contents", RelatedElements=elements,
         RelatingStructure=storey)
    return model.to_string().encode("ascii")


def inspect(model, fixture):
    checks = []

    def compare(name, expected, actual):
        checks.append(dict(name=name, expected=expected, actual=actual, **{"pass": actual == expected}))

    # Independent physical oracle in metres. Quantisation is a diagnostic
    # for these exact rectangular controls only, never a route tolerance.
    expected = {
        "Bench A": ("IfcFurniture", [2.4, 4.75, 1.0], [3.6, 5.25, 1.8], .48, [1., 0., 0.]),
        "Bench B": ("IfcFurniture", [4.75, 4.4, 1.0], [5.25, 5.6, 1.8], .48, [0., 1., 0.]),
    }
    styled = fixture == "FX02"
    if styled:
        expected["Pendant"] = ("IfcLightFixture", [3.9, 4.9, 3.0], [4.1, 5.1, 3.1], .004, [1., 0., 0.])
    scale = unit.calculate_unit_scale(model)
    compare("schema", "IFC4", model.schema)
    compare("metres per source unit", 1.0 if styled else .001, scale)
    world = model.by_type("IfcGeometricRepresentationContext")[0].WorldCoordinateSystem
    compare("world axes and origin", np.eye(4).tolist(), placement.get_axis2placement(world).tolist())
    elements = sorted(model.by_type("IfcElement"), key=lambda x: x.Name)
    compare("element names", sorted(expected), [e.Name for e in elements])
    maps = model.by_type("IfcRepresentationMap")
    compare("representation map count", 1, len(maps))
    compare("mapped instance count", 2, len(maps[0].MapUsage))
    geom = ifcopenshell.geom.settings()
    geom.set("use-world-coords", True)
    records = []
    for obj in elements:
        kind, lo, hi, volume, axis = expected[obj.Name]
        shape = ifcopenshell.geom.create_shape(geom, obj)
        vertices = np.array(shape.geometry.verts).reshape(-1, 3)
        triangles = np.array(shape.geometry.faces).reshape(-1, 3)
        a, b, c = (vertices - vertices.mean(axis=0))[triangles].transpose(1, 0, 2)
        signed_volume = np.einsum("ij,ij->", a, np.cross(b, c))/6
        matrix = placement.get_local_placement(obj.ObjectPlacement)
        matrix[:3, 3] *= scale
        storey = obj.ContainedInStructure[0].RelatingStructure
        building = storey.Decomposes[0].RelatingObject
        project = building.Decomposes[0].RelatingObject
        item = obj.Representation.Representations[0].Items[0]
        is_instance = item.is_a("IfcMappedItem") and item.MappingSource == maps[0]
        material = [rel.RelatingMaterial.Name for rel in obj.HasAssociations
                    if rel.is_a("IfcRelAssociatesMaterial")]
        style_rgb = []
        if is_instance:
            source = item.MappingSource.MappedRepresentation.Items[0]
            style_rgb = [[s.SurfaceColour.Red, s.SurfaceColour.Green, s.SurfaceColour.Blue] for link in source.StyledByItem
                         for style in link.Styles for s in style.Styles if s.is_a("IfcSurfaceStyleShading")]
        actual = dict(guid=obj.GlobalId, entity=obj.is_a(), parents=[project.Name, building.Name, storey.Name],
                      mapped=is_instance, materials=material, rgb=style_rgb,
                      bounds_m=[vertices.min(0).round(8).tolist(), vertices.max(0).round(8).tolist()],
                      signed_volume_m3=round(float(signed_volume), 8), triangles=len(triangles),
                      x_axis=matrix[:3, 0].tolist(), handedness=round(float(np.linalg.det(matrix[:3, :3])), 8))
        has_finish = styled and kind == "IfcFurniture"
        reference = dict(guid=guid(fixture, obj.Name), entity=kind, parents=[fixture, "House", "Level 01"],
                         mapped=kind == "IfcFurniture", materials=["Ash"] if has_finish else [],
                         rgb=[[.7, .5, .3]] if has_finish else [], bounds_m=[lo, hi],
                         signed_volume_m3=volume, triangles=12, x_axis=axis, handedness=1.)
        for key, value in reference.items():
            compare(obj.Name + " " + key, value, actual[key])
        records.append(dict(name=obj.Name, placement_m=matrix.tolist(), **actual))
    return records, checks


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=["export", "import"])
    parser.add_argument("fixture", choices=["FX01", "FX02"])
    args = parser.parse_args()
    fixture = args.fixture
    path = Path("model.ifc")
    control = generate(fixture)
    if args.mode == "export":
        with path.open("xb") as out:
            out.write(control)
    if path.is_symlink() or not path.is_file() or path.stat().st_size != len(control):
        raise ValueError("Expected a regular synthetic file of the exact fixture size")
    payload = path.read_bytes()
    if payload != control:
        raise ValueError("Only exact synthetic lab bytes are permitted")
    model = ifc.file.from_string(payload.decode("ascii"))
    logger = ifc.validate.json_logger()
    ifc.validate.validate(model, logger)
    records, checks = inspect(model, fixture)
    checks.append({"name": "default validation statements", "expected": 0,
                   "actual": len(logger.statements), "pass": not logger.statements})
    losses = [
        "No source-application route credit. These are partial synthetic controls.",
        "UVs, texture assets, lights with photometry, environment, cameras and variants not exercised.",
        "No mirrored instance, wall opening, alternate up-axis or general topology test.",
    ]
    if fixture == "FX02":
        losses.append("Ash RGB and luminaire geometry only. No PBR fidelity or illumination result.")
    report = dict(fixture=fixture, mode=args.mode, schema=model.schema,
                  sha256=hashlib.sha256(payload).hexdigest(), bytes=len(payload),
                  settings=dict(world_coordinates=True, length_output="metre", decimal_places=8),
                  metadata=dict(generator="MODELLOCK synthetic LAB", ifcopenshell=ifc.version,
                                header=model.header.file_name.preprocessor_version,
                                units=(model.by_type("IfcSIUnit")[0].Prefix or "") + "METRE"),
                  inventory=records, checks=checks, losses=losses,
                  status="PASS" if all(test["pass"] for test in checks) else "FAIL")
    Path(args.mode + ".json").write_text(json.dumps(report, indent=2, allow_nan=False) + "\n")


if __name__ == "__main__":
    main()
