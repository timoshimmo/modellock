"""Only for generated, controlled lab07 observations."""

import json
from pathlib import Path
import sys
from coordinates import inverse, multiply
from model import digest, seal, Snapshot, Override

IDENTITY = [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1]


def build(raw, tool, mode="import", run_id="trial-01"):
    if tool not in ("ifc", "fbx") or mode not in ("import", "missing"):
        raise ValueError("unknown route")
    obs = raw[mode]
    meta = obs["metadata"]
    key = raw["inputs"]["model." + tool]["sha256"]
    if key != obs.get("sha256", meta.get("sha256")):
        raise ValueError("wrong input")
    if tool == "ifc" and obs["schema"] != "IFC4":
        raise ValueError("schema")
    if tool == "fbx" and meta["binary_version"] != 7400:
        raise ValueError("variant")
    inv = obs["inventory"]
    scene = dict(
        name=f"{tool.upper()} / {obs['fixture']}",
        objects=[],
        meshes=[],
        materials=[],
        assets=[],
        cameras=[],
        lights=[],
        environment={"rgb": None},
        variants=[],
        activeCamera=None,
        warnings=[dict(code="IMPORT", message=m) for m in obs["losses"]],
    )
    meshes = {}

    def oid(s):
        return "o" + digest(["lab", tool, key, s])[:20]

    def add(s, name, kind, world, parent=None, mesh=None, **rest):
        parent_world = next(
            (r["world"] for r in scene["objects"] if r["id"] == parent), IDENTITY
        )
        mid = None
        if mesh:
            mid = "m" + digest(mesh)
            meshes[mid] = dict(id=mid, **mesh)
        scene["objects"].append(
            dict(
                id=oid(s),
                sourceId=s,
                name=name,
                kind=kind,
                world=world,
                local=multiply(inverse(parent_world), world),
                parent=parent,
                mesh=mid,
                **rest,
            )
        )

    if tool == "ifc":
        groups = set()
        mats = {}
        for x in sorted(inv, key=lambda v: v["guid"]):
            path = []
            parent = None
            for i, name in enumerate(x["parents"]):
                path.append(name)
                ref = x["parentIds"][i]
                if ref not in groups:
                    add(
                        ref,
                        name,
                        "STOREY" if i == 2 else "GROUP",
                        x["storeyWorld"] if i == 2 else IDENTITY,
                        parent,
                        visible=None,
                        metadata={"path": path.copy()},
                    )
                    groups.add(ref)
                parent = oid(ref)
            for mid, name, rgb in zip(
                x["materialIds"], x["materials"], x["rgb"], strict=True
            ):
                mats[mid] = dict(id=mid, rgb=rgb, name=name)
            add(
                x["guid"],
                x["name"],
                "MESH",
                sum(x["placement_m"], []),
                parent,
                dict(vertices=x["vertices"], faces=x["faces"]),
                visible=None,
                materials=x["materialIds"],
                metadata=dict(
                    entity=x["entity"], mapped=x["mapped"], parents=x["parents"]
                ),
            )
        scene["materials"] = list(mats.values())
    else:
        rows = inv["objects"]

        def depth(name):
            path = set()
            while name:
                if name in path:
                    raise ValueError("cycle")
                path.add(name)
                name = rows[name]["parent"]
            return len(path)

        for name in sorted(rows, key=lambda n: (depth(n), rows[n]["lab_id"])):
            x = rows[name]
            s = x["lab_id"]
            kind = x["class"]
            parent = oid(rows[x["parent"]]["lab_id"]) if x["parent"] else None
            mesh = (
                {k: x[k] for k in ("vertices", "faces", "uv")}
                if kind == "MESH"
                else None
            )
            slots = x.get("slots", [])
            canonical_kind = {
                "EMPTY": "GROUP",
                "MESH": "MESH",
                "CAMERA": "CAMERA",
                "LIGHT": "LIGHT",
            }.get(kind, "OPAQUE")
            if canonical_kind == "OPAQUE":
                scene["warnings"].append(
                    dict(
                        code="UNSUPPORTED",
                        message=f"{s} · {kind} · unknown protected scope, blocked",
                    )
                )
            add(
                s,
                name,
                canonical_kind,
                x["world_matrix"],
                parent,
                mesh,
                visible=x["visible"],
                materials=slots,
                faceSlots=x["face_slots"] if slots else [],
                metadata={
                    "class": kind,
                    "sharedWith": next((g for g in inv["mesh_users"] if name in g), []),
                },
            )
            for field in ("light", "camera"):
                if field in x:
                    scene[field + "s"].append(
                        dict(objectId=oid(s), name=name, **x[field])
                    )
        for name, m in sorted(inv["materials"].items()):
            maps = m["base_color_images"]
            if maps:
                if len(maps) != 1 or maps[0]["name"] != "texture.png":
                    raise ValueError("unknown dependency")
                h = meta["texture_sha256"]
                expected = (
                    None
                    if mode == "missing"
                    else raw["inputs"]["texture.png"]["sha256"]
                )
                if h != expected:
                    raise ValueError("texture mismatch")
                scene["assets"] = [
                    dict(id="texture.png", state="local" if h else "missing", sha256=h)
                ]
            scene["materials"].append(
                dict(
                    id=name,
                    name=name,
                    roughness=m["Roughness"],
                    metallic=m["Metallic"],
                    texture="texture.png" if maps else None,
                )
            )
        scene["variants"] = [
            dict(name=n, kind="layer", members=None) for n in inv["view_layers"]
        ]
        scene["environment"]["rgb"] = inv["world_rgb"]
        if inv["active_camera"]:
            scene["activeCamera"] = oid(rows[inv["active_camera"]]["lab_id"])
    scene["meshes"] = list(meshes.values())
    return seal(
        dict(
            schemaVersion="0.7.0",
            project={"id": "lab"},
            source=dict(
                format="IFC4" if tool == "ifc" else "FBX7400",
                fixture=obs["fixture"],
                sha256=key,
                metadata=dict(
                    observed=meta, export=raw["source"]["settings"], mode=mode
                ),
            ),
            frame=dict(
                unit="m",
                up="Z",
                handedness="right",
                origin=[0.0, 0.0, 0.0],
                adapterToWorld=IDENTITY,
                worldToAdapter=IDENTITY,
            ),
            run=dict(
                id=run_id,
                adapter=tool + "-07",
                settings=dict(
                    lab06Audit=obs["settings"],
                    geometry="local metres, native precision",
                ),
                eligibility="BLOCKED",
            ),
            scene=scene,
        )
    )


if __name__ == "__main__":
    root = Path(__file__).parent
    for tool, target in [("fbx", "scene"), ("ifc", "ifc")]:
        x = json.loads((Path(sys.argv[1]) / (tool + "-FX02.json")).read_bytes())
        (root / (target + ".json")).write_bytes(build(x, tool) + b"\n")
    schema = Snapshot.model_json_schema()
    extra = Override.model_json_schema()
    schema["$defs"]["Override"] = extra
    (root / "schema.json").write_text(json.dumps(schema, indent=2) + "\n")
