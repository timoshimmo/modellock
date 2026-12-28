"""Independent E06 labels for disposable copies of the lab07 FX02 FBX snapshot.

No comparator imports. A label describes the candidate relative to the frozen
lab reference, not a claim of source fidelity, rendering or delivery eligibility.
"""
from copy import deepcopy
import json


def _object(candidate, name):
    match, = (x for x in candidate["scene"]["objects"] if x["name"] == name)
    return match


def _mesh(candidate):
    mesh, = candidate["scene"]["meshes"]
    return mesh


def _rotate(node):
    # Postmultiply both transforms by a local quarter turn around Z.
    for key in ("local", "world"):
        m = node[key]
        for r in (0, 4, 8):
            m[r], m[r+1] = m[r+1], -m[r]


def _translate(node):
    # UnitB's parent maps +X to +X. View is a root.
    for key in ("local", "world"):
        node[key][3] += 0.25


def _label(geometry="SAME", camera="SAME", appearance="SAME"):
    return dict(geometry=geometry, camera=camera, appearance=appearance)


def _blocked():
    return _label("BLOCKED", "BLOCKED", "BLOCKED")


def cases(snapshot):
    """Yield ID, controlled delta, independent child and three expected outcomes."""
    if (snapshot["schemaVersion"], snapshot["source"]["format"],
            snapshot["source"]["fixture"]) != ("0.7.0", "FBX7400", "FX02"):
        raise ValueError("requires lab07 FBX7400 FX02 version 0.7.0")
    c = json.loads(json.dumps(snapshot, allow_nan=False))
    yield "M01", "Reload the untouched snapshot", c, _label()

    c = deepcopy(snapshot)
    c["overrides"] = [{"objectId": _object(c, "UnitA")["id"], "slot": 0,
                       "tint": [0.2, 0.4, 0.6]}]
    yield "M02", "UnitA slot 0 approved tint only", c, _label(appearance="CHANGED")

    c = deepcopy(snapshot)
    c["frame"]["unit"] = "mm"
    for v in _mesh(c)["vertices"]:
        v[:] = [x * 1000 for x in v]
    for node in c["scene"]["objects"]:
        for field in ("local", "world"):
            for i in (3, 7, 11):
                node[field][i] *= 1000
    for key in ("clip_start", "clip_end"):
        c["scene"]["cameras"][0][key] *= 1000
    yield "M03", "Metres to mm including pose and clips, optics already mm", c, _label()

    c = deepcopy(snapshot)
    c["frame"]["handedness"] = "left"
    for node in c["scene"]["objects"]:
        for field in ("local", "world"):
            for i in (1, 2, 3, 4, 8):
                node[field][i] *= -1
    mesh = _mesh(c)
    for v in mesh["vertices"]:
        v[0] *= -1
    start = 0
    for face in mesh["faces"]:
        face.reverse()
        end = start + len(face)
        for layer in mesh["uv"]:
            layer[start:end] = layer[start:end][::-1]
        start = end
    yield "M04", "Reflect X basis, conjugate poses, reverse faces and UV corners", c, _label()

    c = deepcopy(snapshot)
    mesh = _mesh(c)
    permutation = list(reversed(range(len(mesh["vertices"]))))
    c["vertexMap"] = {mesh["id"]: permutation}
    mesh["vertices"].reverse()
    for face in mesh["faces"]:
        face[:] = [permutation[i] for i in face]
    yield "M05", "Reverse vertex indexing with inverse face correspondence", c, _label()

    c = deepcopy(snapshot)
    _mesh(c)["vertices"][0][0] += 0.025
    yield "M06", "Move shared vertex 0 by +0.025 m local X", c, _label("CHANGED")

    c = deepcopy(snapshot)
    for face in _mesh(c)["faces"]:
        face[:] = [{0: 3, 3: 0}.get(i, i) for i in face]
    yield "M07", "Swap indices 0 and 3 in connectivity only, preserving counts", c, _label("CHANGED")

    for suffix, action, label in [("a", _translate, "+0.25 m X"), ("b", _rotate, "+90 deg local Z")]:
        c = deepcopy(snapshot)
        action(_object(c, "UnitB"))
        yield "M08"+suffix, "UnitB placement " + label, c, _label("CHANGED")

    c = deepcopy(snapshot)
    c["scene"]["objects"].remove(_object(c, "Right"))
    yield "M09", "Remove Right occurrence", c, _label("CHANGED")

    c = deepcopy(snapshot)
    duplicate = deepcopy(_object(c, "UnitA"))
    duplicate.update(id="synthetic-copy", sourceId="synthetic-copy-source")
    c["scene"]["objects"].append(duplicate)
    yield "M10", "Additional UnitA instance sharing the original mesh", c, _label("CHANGED")

    c = deepcopy(snapshot)
    a, b = _object(c, "UnitA"), _object(c, "UnitB")
    a["id"], b["id"] = b["id"], a["id"]
    yield "M11a", "Swap occurrence IDs without changing source IDs", c, _label("CHANGED")

    c = deepcopy(snapshot)
    _object(c, "UnitB")["id"] = _object(c, "UnitA")["id"]
    yield "M11b", "Duplicate UnitA occurrence ID", c, _label("BLOCKED")

    c = deepcopy(snapshot)
    node = _object(c, "UnitA")
    node.update(parent=None, local=node["world"].copy())
    yield "M12", "Reparent UnitA to root with identical world pose", c, _label("CHANGED")

    c = deepcopy(snapshot)
    for key in ("local", "world"):
        for i in (0, 4, 8):
            _object(c, "UnitA")[key][i] *= 2
    yield "M13", "Double local X scale of UnitA", c, _label("CHANGED")

    c = deepcopy(snapshot)
    _object(c, "UnitA")["faceSlots"][:2] = [0, 1]
    yield "M14", "Move UnitA protected material boundary to face 1", c, _label("CHANGED")

    c = deepcopy(snapshot)
    for v in _mesh(c)["vertices"]:
        if v[2] > 0:
            v[2] += 0.1
    yield "M15", "Simulate evaluated displacement of upper vertices +0.1 m Z", c, _label("CHANGED")

    for suffix, action, label in [("a", _translate, "+0.25 m X"), ("b", _rotate, "+90 deg local Z")]:
        c = deepcopy(snapshot)
        action(_object(c, "View"))
        yield "M16"+suffix, "Locked View " + label, c, _label(camera="CHANGED")

    for suffix, key, value in [("a", "type", "ORTHO"), ("b", "lens", 60.0),
                               ("c", "clip_start", 0.5), ("d", "framing", "2:1"),
                               ("e", "clip_end", 800.0)]:
        c = deepcopy(snapshot)
        c["scene"]["cameras"][0][key] = value
        yield "M17"+suffix, f"View {key} changed to {value}", c, _label(camera="CHANGED")

    c = deepcopy(snapshot)
    c["frame"]["unit"] = "mm"
    yield "M18", "Declare mm without converting numbers", c, _label("CHANGED", "CHANGED")

    c = deepcopy(snapshot)
    c["frame"]["handedness"] = "left"
    yield "M19", "Declare reflected X basis without compensating pose", c, _label("CHANGED", "CHANGED")

    c = deepcopy(snapshot)
    c["fault"] = "LOSS"
    c["scene"]["objects"].remove(_object(c, "Lintel"))
    yield "M20", "Incomplete import loses Lintel", c, _blocked()

    c = deepcopy(snapshot)
    faces = _mesh(c)["faces"]
    faces[0] = faces[1].copy()
    yield "M21a", "Duplicate face creates non-manifold edges", c, _label("BLOCKED")

    c = deepcopy(snapshot)
    face = _mesh(c)["faces"][0]
    face[1] = face[0]
    yield "M21b", "Repeated adjacent vertex creates zero-length edge", c, _label("BLOCKED")

    c = deepcopy(snapshot)
    c["fault"] = "DEPENDENCY"
    c["scene"]["assets"][0].update(state="missing", sha256=None)
    yield "M22a", "Missing texture, geometry evidence intact", c, _label(appearance="BLOCKED")

    for key, fault, label in [("M22b", "UNSUPPORTED", "Unsupported representation"),
                              ("M23", "UNAVAILABLE", "Verifier unavailable"),
                              ("M24", "STALE", "Capture from stale attempt")]:
        c = deepcopy(snapshot)
        c["fault"] = fault
        yield key, label, c, _blocked()
