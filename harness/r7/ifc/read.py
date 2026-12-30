"""Read newly generated Bonsai IFC in a fresh 0.8.4 process. Synthetic only."""

import json
from pathlib import Path
import sys

import ifcopenshell as ifc
import ifcopenshell.geom
import ifcopenshell.util.unit
import ifcopenshell.validate

from spec import design, PIN


def triples(flat):
    return [list(flat[i : i + 3]) for i in range(0, len(flat), 3)]


def observe(case):
    d = design(case)
    model = ifc.open("native.ifc")
    meta = json.loads(Path("ids.json").read_bytes())
    log = ifc.validate.json_logger()
    ifc.validate.validate(model, log)
    if log.statements:
        raise ValueError(str(log.statements[:1]))
    if (
        model.header.file_name.originating_system != "Bonsai 0.8.5"
        or model.header.file_name.preprocessor_version != "IfcOpenShell 0.8.5"
        or (model.schema, meta["schema"], meta["writer"], meta["blender"], ifc.version)
        != ("IFC4", "IFC4", "0.8.5", "5.1.0", "0.8.4")
        or ifc.util.unit.get_project_unit(model, "LENGTHUNIT").Name != "METRE"
        or ifc.util.unit.calculate_unit_scale(model) != 1
    ):
        raise ValueError("build or units")
    elements = model.by_type("IfcElement")
    ids = {p.Name: p.GlobalId for p in elements}
    if (
        len(elements) != len(set(ids.values()))
        or ids != meta["ids"]
        or set(ids) != set(d["inventory"]["solids"])
    ):
        raise ValueError("proxy identity")
    cfg = ifc.geom.settings()
    cfg.set("use-world-coords", True)
    cfg.set("apply-default-materials", False)
    meshes = {}
    for p in elements:
        shape = ifc.geom.create_shape(cfg, p)
        g = shape.geometry
        styles = []
        for rep in p.Representation.Representations:
            for item in rep.Items:
                for link in item.StyledByItem:
                    for style in link.Styles:
                        for layer in style.Styles:
                            if layer.is_a("IfcSurfaceStyleRendering"):
                                rgb = layer.SurfaceColour
                                styles.append(
                                    {
                                        "name": style.Name,
                                        "rgb": [rgb.Red, rgb.Green, rgb.Blue],
                                    }
                                )
        meshes[p.Name] = dict(
            vertices=triples(g.verts),
            faces=triples(g.faces),
            kind=p.is_a(),
            surface_styles=styles,
            materials=[
                r.RelatingMaterial.Name
                for r in p.HasAssociations
                if r.is_a("IfcRelAssociatesMaterial")
                and r.RelatingMaterial.is_a("IfcMaterial")
            ],
        )
    omitted = [
        "element semantics",
        "instance sharing and local mirrors",
        "source hierarchy and storeys",
    ]
    if case == "FX02":
        omitted.extend(
            ["camera and light", "UV and both BMPs", "metallic and roughness"]
        )
    return dict(
        meshes=meshes,
        schema=model.schema,
        units="world metres",
        validation_statements=0,
        ids_match=True,
        design_sha256=PIN,
        reader=ifc.version,
        writer=model.header.file_name.originating_system,
        omitted_by_author=omitted,
        delivery="BLOCKED",
    )


if __name__ == "__main__":
    Path("readback.json").write_text(
        json.dumps(observe(sys.argv[1]), indent=2, sort_keys=True, allow_nan=False)
        + "\n"
    )
