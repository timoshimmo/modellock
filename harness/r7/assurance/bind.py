"""Bind the exact oriented IFC triangle multiset to the authored rehearsal."""

from collections import Counter
from copy import deepcopy
import json
import math
from pathlib import Path
import sys

from harness.r7.render import trial

LAB = Path(__file__).resolve().parents[1]


def oriented(mesh):
    for face in mesh["faces"]:
        if len(face) != 3 or any(
            type(i) is not int or not 0 <= i < len(mesh["vertices"]) for i in face
        ):
            raise ValueError("index")
        tri = tuple(tuple(mesh["vertices"][i]) for i in face)
        yield min(tri[i:] + tri[:i] for i in range(3))


def bind(meshes, job):
    """Map IFC points into an existing split-UV layout. No snapping or fitting."""
    result = deepcopy(job)
    claimed = {}
    for key, obj in result["objects"].items():
        source = "rear" if key == "chart" else key.replace("_", ".")
        if source not in meshes:
            raise ValueError("identity")
        raw = meshes[source]
        for point in raw["vertices"] + obj["vertices"]:
            if (
                type(point) is not list
                or len(point) != 3
                or not all(
                    type(n) in (float, int) and abs(n) < 100 and math.isfinite(n)
                    for n in point
                )
            ):
                raise ValueError("invalid coordinate")
        lookup = {tuple(p): p for p in raw["vertices"]}
        if len(lookup) != len(raw["vertices"]) or len(lookup) != 8:
            raise ValueError("ambiguous corner")
        points = []
        for p in obj["vertices"]:
            if tuple(p) not in lookup:
                raise ValueError("coordinate mismatch")
            points.append(list(lookup[tuple(p)]))
        obj["vertices"] = points
        claimed.setdefault(source, Counter()).update(oriented(obj))
    if claimed.keys() != meshes.keys() or len(claimed) != 12:
        raise ValueError("inventory")
    for name, counts in claimed.items():
        if counts != Counter(oriented(meshes[name])) or sum(counts.values()) != 12:
            raise ValueError("oriented triangle mismatch")
    return result


def inputs():
    data = json.loads((LAB / "ifc/evidence.json").read_bytes())["FX02"]
    if data["ids_match"] is not True or data["validation_statements"] != 0:
        raise ValueError("IFC evidence")
    return data["meshes"], trial.build()[1]


if __name__ == "__main__":
    root = Path(sys.argv[1])
    root.mkdir(mode=0o700)
    meshes, design = inputs()
    job = bind(meshes, design)
    if job != design:
        raise ValueError("layout change")
    for engine in ("cycles", "mitsuba"):
        trial.check(job, engine, trial.launch(root / engine, engine, job))
    trial.summarize(root)
    for name in ("pair.png", "evidence.json"):
        if (LAB / "render" / name).read_bytes() != (root / name).read_bytes():
            raise ValueError("render drift: " + name)
    print("Matched both IFC-backed render captures and plate")
