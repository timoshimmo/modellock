"""Exact, source-local evidence for Atrium 01. No route tolerance or general eligibility."""

import json

from .jobs import IMPORT, Denied, digest, need, pins, sha

FACTS = IMPORT.with_name("facts.json")
FACT_DIGEST = "f769e799218ac81e792ac66fb54e3953963c711affcf97bf8be1a5e8d6060230"


def fact_bytes() -> bytes:
    try:
        need(not FACTS.is_symlink(), "IMPORT_FACTS_INVALID")
        data = FACTS.read_bytes()
    except OSError as exc:
        raise Denied("IMPORT_FACTS_INVALID") from exc
    need(sha(data) == FACT_DIGEST, "IMPORT_FACTS_INVALID")
    return data


def _facts():
    facts = json.loads(fact_bytes())
    need(
        isinstance(facts, dict)
        and facts.get("schema") == "fbx-facts/2"
        and pins() == dict(source=facts.get("source"), scene=facts.get("baseline")),
        "IMPORT_FACTS_INVALID",
    )
    return facts


def protected(scene: dict) -> dict:
    """Preserve baseline placement and assignments. Compare baked geometry at full precision."""
    facts = _facts()
    cameras = scene.get("cameras")
    need(
        isinstance(cameras, list)
        and len(cameras) == 1
        and isinstance(cameras[0], dict)
        and cameras[0].get("id") == facts["camera"]["id"],
        "VERIFICATION_BLOCKED",
    )
    records = facts["objects"]
    objects = {}
    for obj in scene["objects"]:
        key = obj["id"]
        need(key in records and key not in objects, "VERIFICATION_BLOCKED")
        record = records[key]
        vertices, faces = obj["vertices"], obj["faces"]
        need(vertices and faces, "VERIFICATION_BLOCKED")
        axes = list(zip(*vertices, strict=True))
        objects[key] = dict(
            id=key,
            sourceId=record["sourceId"],
            parent=obj["parent"],
            signature=digest({k: v for k, v in obj.items() if k != "color"}),
            topology=digest(faces),
            vertices=len(vertices),
            faces=len(faces),
            polygons=record["polygons"],
            local=record["local"],
            world=record["world"],
            bounds=dict(min=list(map(min, axes)), max=list(map(max, axes))),
            material=dict(
                name=record["material"],
                slot=record["slot"],
                firstTriangle=0,
                count=len(faces),
            ),
            unavailable=dict(ifc="FBX model without an IFC GlobalId"),
        )
    need(objects.keys() == records.keys(), "VERIFICATION_BLOCKED")
    return dict(
        schema="protected/2",
        source=facts["source"],
        baseline=facts["baseline"],
        facts=FACT_DIGEST,
        space="world metres Z-up",
        transforms="row-major import matrices, baked into vertices",
        mapping="FBX Model ID by unique name in this source",
        cameras=scene["cameras"],
        objects=objects,
    )


def classify(objects, materials, textures):
    """Check declared dependencies. Constant base colours need no maps or UVs."""
    available = set(textures["embedded"] + textures["external"]) - set(
        textures["missing"]
    )
    areas = {}
    for key, obj in objects.items():
        name = obj["material"]
        if name is None:
            areas[key] = "geometry only"
        elif name not in materials:
            areas[key] = "missing assets"
        else:
            material = materials[name]
            refs = material["textures"]
            if not refs:
                areas[key] = (
                    "flat colours"
                    if "Base Color" in material["channels"]
                    else "material names"
                )
            elif not available.issuperset(refs):
                areas[key] = "missing assets"
            elif not obj["uv"]:
                areas[key] = "partial"
            else:
                areas[key] = "complete"
    states = set(areas.values())
    need(states, "IMPORT_FACTS_INVALID")
    if len(states) == 1:
        classification = next(iter(states))
    elif states & {"missing assets", "partial"}:
        classification = "partial"
    else:
        classification = "mixed"
    return dict(
        classification=classification,
        areas=areas,
        incomplete=sorted(
            key
            for key, status in areas.items()
            if status not in ("complete", "flat colours")
        ),
    )


def audit(scene: dict) -> dict:
    facts = _facts()
    need(digest(scene) == facts["baseline"], "SCENE_DRIFT")
    objects = scene["objects"]
    camera = facts["camera"]
    areas = classify(facts["objects"], facts["materials"], facts["textures"])
    return dict(
        **{k: v for k, v in facts.items() if k != "schema"},
        schema="import-audit/2",
        factsSchema=facts["schema"],
        facts=FACT_DIGEST,
        status="partial",
        **areas,
        recovered=dict(
            geometry=f"{len(objects)} meshes, {sum(len(o['faces']) for o in objects)} triangles",
            hierarchy=f"{sum(o['parent'] is not None for o in objects)} parent links, unique source-local FBX IDs",
            units="FBX metres, Y up to right-handed world metres, Z up. FBX world zero retained.",
            materials=f"{len(facts['materials'])} materials, one slot per mesh. Only opaque base colour enters the preview.",
            channels="Imported Principled inputs include Blender defaults. Authorship is unknown.",
            uv=f"{sum(len(o['uv']) for o in facts['objects'].values())} UV layers",
            textures="No embedded or external references. No missing images.",
            lights=f"{len(facts['lights'])} light objects",
            cameras=(
                f"{camera['id']} perspective, {camera['lensMm']:g} mm lens, "
                f"{camera['sensorWidthMm']:g} × {camera['sensorHeightMm']:g} mm film, "
                f"{camera['exchange']['AspectWidth']:g} × {camera['exchange']['AspectHeight']:g} frame, "
                "transform, horizontal field of view and clipping"
            ),
        ),
        unavailable=dict(
            georeferencing="World zero is local. No surveyed origin or geographic datum established.",
            environment="The FBX adapter cannot recover the authored world.",
            settings="Source render settings are not carried by this route.",
            scenes="Only a single imported scene is exposed. No authored views or variants inventory.",
            metadata="Custom property import is disabled.",
            channels="No authored shader graph or provenance for channel defaults.",
        ),
        losses=[
            "FBX lost active camera selection. Choose Interior explicitly.",
            "Vertex positions, camera pose and clipping drifted from the authored design. Checks use the imported baseline.",
        ],
        eligibility=dict(
            preview=True,
            verified=False,
            reason="Synthetic preview only. Route fidelity and tolerances await review.",
        ),
    )
