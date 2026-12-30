"""Exact half-space witnesses for the pinned R10 FBX observations only."""

from fractions import Fraction as Q
from hashlib import sha256
import json
from pathlib import Path

LAB = Path(__file__).resolve().parents[2]
PINS = {
    "r10": "23ad803b2808fe96ba514d9594b6bee62e8f89c7f1ba231fc0fbde31569fb862",
    "r11": "20c4e1bcec1844aa45872d2ca02c20442c85d7c69fc1b8bbc2a2a5becef1d96a",
}
SIDES = ("left", "right", "bottom", "top", "near", "far")


def require(condition):
    if not condition:
        raise ValueError("unresolved projection evidence")


def load(stage):
    data = (LAB / stage / "camera/evidence.json").read_bytes()
    require(sha256(data).hexdigest() == PINS[stage])
    return json.loads(data)


def matrix(rows):
    require(len(rows) == 4)
    for row in rows:
        require(len(row) == 4 and all(type(x) is float for x in row))
    return [list(map(Q, row)) for row in rows]


def inverse(m):
    # Invert the recorded affine transform without assuming orthonormal columns.
    a = [row + [Q(i == j) for j in range(4)] for i, row in enumerate(m)]
    for col in range(4):
        pivot = next((i for i in range(col, 4) if a[i][col]), None)
        require(pivot is not None)
        a[pivot], a[col] = a[col], a[pivot]
        a[col] = [x / a[col][col] for x in a[col]]
        for i in range(4):
            if i != col:
                a[i] = [x - a[i][col] * y for x, y in zip(a[i], a[col])]
    return [row[4:] for row in a]


def transform(m, p):
    return [sum(x * y for x, y in zip(row, p, strict=True)) for row in m]


def camera(record, model):
    require(record["type"] == "PERSP" and model in ("settings", "matrix"))
    for field, count in (
        ("region", 4),
        ("clip", 2),
        ("sensor", 2),
        ("shift", 2),
        ("pixel_aspect", 2),
    ):
        require(
            len(record[field]) == count and all(type(x) is float for x in record[field])
        )
    require(
        type(record["lens"]) is float
        and record["lens"] > 0
        and min(record["sensor"]) > 0
    )
    require(
        len(record["resolution"]) == 2
        and all(
            type(n) is int and n > 0 for n in (*record["resolution"], record["percent"])
        )
    )
    world = matrix(record["world"])
    require(world[3] == [0, 0, 0, 1])
    view = inverse(world)
    p = matrix(record["projection"])
    require(p[3] == [0, 0, -1, 0])
    near, far = map(Q, record["clip"])
    require(0 < near < far)
    width, height = (n * record["percent"] // 100 for n in record["resolution"])
    ax, ay = map(Q, record["pixel_aspect"])
    require(min(width, height, ax, ay) > 0)
    aspect = width * ax / (height * ay)
    fit = record["fit"]
    require(fit in ("AUTO", "HORIZONTAL", "VERTICAL"))
    horizontal = fit == "HORIZONTAL" or (fit == "AUTO" and aspect >= 1)
    # Blender AUTO uses sensor width even for portrait fit.
    sensor = Q(record["sensor"][int(fit == "VERTICAL")])
    focal = 2 * Q(record["lens"]) / sensor
    shift_x, shift_y = map(Q, record["shift"])
    xscale, yscale = (Q(1), aspect) if horizontal else (1 / aspect, Q(1))
    require(record["border"] is record["crop"] and type(record["crop"]) is bool)
    xmin, ymin, xmax, ymax = (
        map(Q, record["region"]) if record["crop"] else (0, 0, 1, 1)
    )
    require(0 <= xmin < xmax <= 1 and 0 <= ymin < ymax <= 1)

    def margins(point):
        local = transform(view, point)
        x, y, z, w = transform(p, local)
        if model == "settings":
            x = xscale * (focal * local[0] - 2 * shift_x * w)
            y = yscale * (focal * local[1] - 2 * shift_y * w)
            depth = (w - near, far - w)
        else:
            depth = (z + w, w - z)
        return (
            x - (2 * xmin - 1) * w,
            (2 * xmax - 1) * w - x,
            y - (2 * ymin - 1) * w,
            (2 * ymax - 1) * w - y,
            *depth,
        )

    return margins


def compare(source, other, model):
    functions = [camera(c, model) for c in (source, other)]
    world = matrix(source["world"])
    result = {}
    for i, name in enumerate(SIDES):
        # Traverse the authored horizontal and vertical axes at 2 m,
        # then the optical axis. Each half-space is affine in t.
        def point(t):
            a = [Q(0), Q(0), Q(-2), Q(1)]
            a[i // 2] = t if i < 4 else -t
            return transform(world, a)

        roots = []
        for fn in functions:
            b = fn(point(Q(0)))[i]
            slope = fn(point(Q(1)))[i] - b
            require(slope != 0)
            roots.append(-b / slope)
        if roots[0] == roots[1]:
            continue
        witness = list(map(float, point(sum(roots) / 2)))
        inside = []
        for fn in functions:
            values = fn(list(map(Q, witness)))
            require(all(v > 0 for j, v in enumerate(values) if i != j))
            require(values[i] != 0)
            inside.append(values[i] > 0)
        require(inside[0] != inside[1])
        result[name] = dict(
            world_m=witness[:3], source_inside=inside[0], other_inside=inside[1]
        )
    return result


def report():
    records = load("r10")["cases"]
    frames = load("r11")["frames"]
    results = {}
    for name, case in records.items():
        require(frames[name]["source"]["rgb8"] == frames[name]["staged"]["rgb8"])
        results[name] = {
            stage: {
                model: compare(case["source"], case[stage], model)
                for model in ("matrix", "settings")
            }
            for stage in ("imported", "staged")
        }
    return dict(delivery="BLOCKED", sources=PINS, witnesses=results)


if __name__ == "__main__":
    print(json.dumps(report(), sort_keys=True, indent=2, allow_nan=False))
