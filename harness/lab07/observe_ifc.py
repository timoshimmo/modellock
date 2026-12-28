import base_ifc as api

original = api.inspect


def observe(model, fixture):
    records, checks = original(model, fixture)
    settings = api.ifcopenshell.geom.settings()
    for row in records:
        obj = model.by_guid(row["guid"])
        storey = obj.ContainedInStructure[0].RelatingStructure
        building = storey.Decomposes[0].RelatingObject
        project = building.Decomposes[0].RelatingObject
        row["parentIds"] = [p.GlobalId for p in (project, building, storey)]
        row["storeyWorld"] = api.placement.get_local_placement(storey.ObjectPlacement)
        row["storeyWorld"][:3, 3] *= api.unit.calculate_unit_scale(model)
        row["storeyWorld"] = row["storeyWorld"].flatten().tolist()
        row["materialIds"] = [
            str(r.RelatingMaterial.id())
            for r in obj.HasAssociations
            if r.is_a("IfcRelAssociatesMaterial")
        ]
        shape = api.ifcopenshell.geom.create_shape(settings, model.by_guid(row["guid"]))
        row["vertices"] = api.np.array(shape.geometry.verts).reshape(-1, 3).tolist()
        row["faces"] = api.np.array(shape.geometry.faces).reshape(-1, 3).tolist()
    return records, checks


api.inspect = observe
api.main()
