"""Only the immutable lab06 synthetic FX02 specimen. Run in a disposable guest."""

from hashlib import sha256
import json
from pathlib import Path


def main():
    path = Path("model.ifc")
    if path.is_symlink() or not path.is_file() or path.stat().st_size != 2773:
        raise ValueError("expected synthetic IFC")
    data = path.read_bytes()
    key = sha256(data).hexdigest()
    if key != "3e41b94059281f2be8e6c87ac41c4c48be8726586770972c39fa1511431e1f90":
        raise ValueError("IFC digest")

    import ifcopenshell.geom
    import numpy as np

    if ifcopenshell.version != "0.8.4":
        raise ValueError("expected IfcOpenShell 0.8.4")
    model = ifcopenshell.file.from_string(data.decode("ascii"))
    (project,) = model.by_type("IfcProject")
    (unit,) = project.UnitsInContext.Units
    if model.schema != "IFC4" or unit.Name != "METRE" or unit.Prefix:
        raise ValueError("unexpected IFC schema or unit")
    config = ifcopenshell.geom.settings()
    config.set("use-world-coords", True)
    records = {}
    for obj in sorted(model.by_type("IfcObjectDefinition"), key=lambda x: x.id()):
        record = {"id": obj.GlobalId, "type": obj.is_a()}
        records[obj.Name] = record
        if not obj.is_a("IfcElement"):
            record["parent"] = (
                obj.Decomposes[0].RelatingObject.Name if obj.Decomposes else None
            )
            continue

        record["parent"] = obj.ContainedInStructure[0].RelatingStructure.Name
        shape = ifcopenshell.geom.create_shape(config, obj)
        points = np.asarray(shape.geometry.verts).reshape(-1, 3)
        triangles = np.asarray(shape.geometry.faces).reshape(-1, 3)
        a, b, c = (points - points.mean(axis=0))[triangles].transpose(1, 0, 2)
        volume = np.sum(a * np.cross(b, c)) / 6
        item = obj.Representation.Representations[0].Items[0]
        mapped = item.is_a("IfcMappedItem")
        solid = item.MappingSource.MappedRepresentation.Items[0] if mapped else item
        record.update(
            vertices=len(points),
            triangles=len(triangles),
            bounds_m=[points.min(0).round(8).tolist(), points.max(0).round(8).tolist()],
            volume_m3=round(float(volume), 8),
            mapping=item.MappingSource.id() if mapped else None,
            materials=[
                r.RelatingMaterial.Name
                for r in obj.HasAssociations
                if r.is_a("IfcRelAssociatesMaterial")
            ],
            rgb=[
                list(s.SurfaceColour)[1:]
                for link in solid.StyledByItem
                for style in link.Styles
                for s in style.Styles
                if s.is_a("IfcSurfaceStyleShading")
            ],
        )
    result = dict(
        sha256=key,
        engine=ifcopenshell.version,
        schema=model.schema,
        unit=unit.Name,
        objects=records,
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
