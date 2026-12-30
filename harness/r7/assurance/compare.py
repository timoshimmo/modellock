"""Finite R6 cuboid controls only. Shape diagnostics never grant eligibility."""

from collections import Counter, defaultdict
from hashlib import sha256
from itertools import product
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
LAB = HERE.parent
ORACLE = LAB.parent / "r6/oracle/evidence.json"
DESIGNS = json.loads(ORACLE.read_bytes())["designs"]
CORNERS = set(product((0, 1), repeat=3))


def require(ok):
    if not ok:
        raise ValueError("missing or unsupported cuboid evidence")


def bounds(design):
    return {
        name: [
            [n / 1000 for n in design["points"][f"{name}.{end}"]]
            for end in ("min", "max")
        ]
        for name in design["inventory"]["solids"]
    }


def measure(mesh, target):
    vertices, faces = mesh["vertices"], mesh["faces"]
    require(
        type(vertices) is list
        and type(faces) is list
        and 8 <= len(vertices) <= 36
        and len(faces) == 12
    )
    lo, hi = target
    mid = [(a + b) / 2 for a, b in zip(lo, hi)]
    codes = []
    positions = {}
    distances = []
    for point in vertices:
        require(
            type(point) is list
            and len(point) == 3
            and all(
                type(n) in (int, float) and math.isfinite(n) and abs(n) < 100
                for n in point
            )
        )
        require(all(p != m for p, m in zip(point, mid)))
        code = tuple(int(p > m) for p, m in zip(point, mid))
        codes.append(code)
        require(positions.setdefault(code, point) == point)
        distances.append(
            math.dist(point, [target[t][axis] for axis, t in enumerate(code)])
        )
    require(positions.keys() == CORNERS)
    sides = defaultdict(list)
    used = set()
    winding = 0
    for face in faces:
        require(
            type(face) is list
            and len(face) == 3
            and all(type(i) is int and 0 <= i < len(vertices) for i in face)
        )
        used.update(face)
        tri = [codes[i] for i in face]
        require(len(set(tri)) == 3)
        fixed = [i for i in range(3) if len({p[i] for p in tri}) == 1]
        require(len(fixed) == 1)
        k = fixed[0]
        pole = tri[0][k]
        sides[k, pole].append(set(tri))
        a, b, c = [positions[t] for t in tri]
        x, y = (k + 1) % 3, (k + 2) % 3
        normal = (b[x] - a[x]) * (c[y] - a[y]) - (b[y] - a[y]) * (c[x] - a[x])
        require(math.isfinite(normal) and normal != 0)
        winding += int((normal > 0) != bool(pole))
    require(len(used) == len(vertices) and len(sides) == 6)
    for pair in sides.values():
        require(len(pair) == 2)
        common = pair[0] & pair[1]
        require(len(common) == 2)
        a, b = common
        # Two complementary triangles must share a diagonal, never a box edge.
        require(sum(i != j for i, j in zip(a, b)) == 2)
    return dict(
        max_corner_m=max(distances),
        inward=winding,
        triangles=len(faces),
        result="CHANGED" if winding or max(distances) != 0 else "EXACT_SUBSET",
    )


def compare(meshes, design):
    expected = bounds(design)
    if type(meshes) is not dict or meshes.keys() != expected.keys():
        return {"result": "BLOCKED", "reason": "inventory"}
    report = {}
    for name in sorted(expected):
        try:
            report[name] = measure(meshes[name], expected[name])
        except (KeyError, ValueError, TypeError, OverflowError):
            report[name] = {"result": "BLOCKED"}
    counts = Counter(m["result"] for m in report.values())
    result = (
        "BLOCKED"
        if counts["BLOCKED"]
        else "CHANGED"
        if counts["CHANGED"]
        else "EXACT_SUBSET"
    )
    return dict(result=result, counts=dict(counts), objects=report)


def capture():
    data = {}
    blobs = {"oracle": ORACLE, "plate": LAB / "render/pair.png"}
    for key in ("fbx", "ifc", "render"):
        blobs[key] = LAB / key / "evidence.json"
        data[key] = json.loads(blobs[key].read_bytes())
    hashes = {k: sha256(path.read_bytes()).hexdigest() for k, path in blobs.items()}
    records = {
        f"{key}/{family}": compare(data[key][family]["meshes"], design)
        for key in ("fbx", "ifc")
        for family, design in DESIGNS.items()
    }
    for family, design in DESIGNS.items():
        fbx = data["fbx"][family]
        records[f"author/{family}"] = compare(fbx["source"]["meshes"], design)
        if family == "FX02":
            records["embedded/FX02"] = compare(
                fbx["other"]["embedded"]["meshes"], design
            )
    require(data["render"]["bounds"] == bounds(DESIGNS["FX02"]))
    return dict(
        inputs=hashes,
        comparisons=records,
        render_scope="design bounds only",
        delivery="BLOCKED",
        approval="PENDING",
    )


if __name__ == "__main__":
    print(json.dumps(capture(), sort_keys=True, indent=2, allow_nan=False))
