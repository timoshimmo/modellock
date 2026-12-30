"""Private metadata inventory and reproducibility check for the two Bonsai runs."""

from pathlib import Path
from hashlib import sha256
import json
from math import dist, isfinite
from spec import FACES, design, single, swatch, vertices
import sys


def oriented(v, faces):
    result = []
    for face in faces:
        if len(face) != 3 or any(
            type(i) is not int or not 0 <= i < len(v) for i in face
        ):
            raise ValueError("indices")
        tri = [v[i] for i in face]
        result.append(min(tri[n:] + tri[:n] for n in range(3)))
    return sorted(result)


def check(case, result):
    d = design(case)
    meshes = result["meshes"]
    if set(meshes) != set(d["inventory"]["solids"]):
        raise ValueError("names")
    errors = []
    for name, m in meshes.items():
        target = vertices(d, name)
        expected = [[single(x) for x in point] for point in target]
        actual = m["vertices"]
        if any(
            type(point) is not list
            or len(point) != 3
            or any(type(v) not in (int, float) or not isfinite(v) for v in point)
            for point in actual
        ):
            raise ValueError("invalid vertex")
        if sorted(actual) != sorted(expected) or oriented(
            actual, m["faces"]
        ) != oriented(expected, FACES):
            raise ValueError("conversion " + name)
        errors.extend(dist(p, q) for p, q in zip(target, sorted(actual), strict=True))
        expected_styles = []
        if d["appearance"]:
            key = d["appearance"]["slots"][name]
            rgb = d["appearance"]["swatches"][key]["rgb8"]
            expected_styles = [dict(name=key, rgb=swatch(rgb))]
        if (
            m["surface_styles"] != expected_styles
            or m["materials"]
            or m["kind"] != "IfcBuildingElementProxy"
        ):
            raise ValueError("class or style " + name)
    return max(errors)


def inventory(folder):
    files = {}
    for filename in ("ids.json", "native.ifc", "readback.json"):
        buf = (folder / filename).read_bytes()
        files[filename] = dict(bytes=len(buf), sha256=sha256(buf).hexdigest())
    return dict(files=files, ids=json.loads((folder / "ids.json").read_bytes())["ids"])


def collect(a, b):
    evidence = {}
    for case in ("FX01", "FX02"):
        runs = [inventory(r / case) for r in (a, b)]
        if runs[0]["files"]["readback.json"] != runs[1]["files"]["readback.json"]:
            raise ValueError("drift")
        if set(runs[0]["ids"].values()) & set(runs[1]["ids"].values()):
            raise ValueError("unexpected GUID reuse")
        row = json.loads((a / case / "readback.json").read_bytes())
        row["maximum_distance_m"] = check(case, row)
        row["runs"] = runs
        evidence[case] = row
    return evidence


if __name__ == "__main__":
    print(
        json.dumps(
            collect(Path(sys.argv[1]), Path(sys.argv[2])),
            indent=2,
            sort_keys=True,
            allow_nan=False,
        )
    )
