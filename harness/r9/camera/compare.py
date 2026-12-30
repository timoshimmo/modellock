"""Frozen R07-FBX camera observations. Diagnostic only, no camera rebinding."""

from fractions import Fraction
from hashlib import sha256
import json
from math import isfinite
from pathlib import Path

R7 = Path(__file__).resolve().parents[2] / "r7/fbx"
PIN = "3686714b0048ad1a50251e6fedad63f0af6e62a652a66006eae5d9493a2ac52b"


def load(path=R7 / "evidence.json"):
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != PIN:
        raise ValueError("R7 FBX evidence changed")
    return json.loads(raw)["FX02"]


def number(x):
    if type(x) not in (float, int) or not isfinite(x):
        raise ValueError("numeric value required")
    return Fraction(x)


def vector(row, size):
    if type(row) is not list or len(row) != size:
        raise ValueError("wrong dimensions")
    return tuple(map(number, row))


def det(a, b, c):
    return (
        a[0] * (b[1] * c[2] - b[2] * c[1])
        - a[1] * (b[0] * c[2] - b[2] * c[0])
        + a[2] * (b[0] * c[1] - b[1] * c[0])
    )


def projector(view):
    if type(view) is not dict or set(view) != {"world", "lens", "clip", "sensor"}:
        raise ValueError("unexpected view")
    world = view["world"]
    if type(world) is not list or len(world) != 4:
        raise ValueError("world matrix")
    matrix = [vector(row, 4) for row in world]
    if matrix[-1] != (0, 0, 0, 1):
        raise ValueError("non-affine")
    x, y, z, eye = zip(*matrix[:3])
    d = det(x, y, z)
    focal = number(view["lens"])
    width, height = vector(view["sensor"], 2)
    near, far = vector(view["clip"], 2)
    if d <= 0 or min(focal, width, height, near) <= 0 or far <= near:
        raise ValueError("invalid pose, lens, sensor or clipping")

    def project(vertex):
        # Solve for camera-local coordinates in the recorded world basis.
        r = tuple(v - e for v, e in zip(vector(vertex, 3), eye, strict=True))
        depth = -det(x, y, r) / d
        if not near <= depth <= far:
            return None
        u = 144 + 288 * focal * det(r, y, z) / (d * width * depth)
        v = 96 - 192 * focal * det(x, r, z) / (d * height * depth)
        return u, v

    return project


def observe(candidate):
    source = load()["source"]
    result = dict(delivery="BLOCKED", selection="UNRESOLVED", camera="INCONCLUSIVE")
    if type(candidate) is not dict or type(candidate.get("views")) is not dict:
        return result
    views = candidate["views"]
    if set(views) != {"Primary"}:
        result["selection"] = "AMBIGUOUS" if len(views) > 1 else "MISSING_PRIMARY"
        return result
    active = candidate.get("active")
    result["selection"] = (
        "RETAINED"
        if active == "Primary"
        else "MISSING_ACTIVE"
        if active is None
        else "CONFLICT"
    )
    baseline = source["views"]["Primary"]
    view = views["Primary"]
    reference = projector(baseline)
    try:
        imported = projector(view)
    except (ValueError, OverflowError):
        return result
    changed = sorted(k for k in baseline if baseline[k] != view[k])
    result.update(changed=changed, camera="DRIFT" if changed else "MATCHED_SUBSET")
    if result["selection"] != "RETAINED" and not changed:
        result["camera"] = "INCONCLUSIVE"

    common = 0
    transitions = 0
    raster_changes = 0
    worst = None
    for name, mesh in sorted(source["meshes"].items()):
        for index, point in enumerate(mesh["vertices"]):
            a, b = reference(point), imported(point)
            if a is None or b is None:
                transitions += a != b
                continue
            common += 1
            raster_changes += inside(a) != inside(b)
            for axis, delta in zip("uv", (abs(a[0] - b[0]), abs(a[1] - b[1]))):
                if worst is None or delta > worst[0]:
                    worst = delta, name, index, axis
    metrics = dict(
        in_both_depth_ranges=common,
        depth_transitions=transitions,
        raster_transitions=raster_changes,
    )
    if worst is not None:
        delta, name, index, axis = worst
        metrics.update(max_abs_axis_px=float(delta), location=[name, index, axis])
    # Additional synthetic probes on the authored optical axis, midway
    # between corresponding clip distances. These are not scene vertices.
    probes = {}
    for label, a, b in zip(
        ("near", "far"), baseline["clip"], view["clip"], strict=True
    ):
        if a == b:
            continue
        distance = (a + b) / 2
        probe = [row[3] - distance * row[2] for row in baseline["world"][:3]]
        probes[label] = dict(
            source_axis_m=distance,
            source_in_depth=reference(probe) is not None,
            import_in_depth=imported(probe) is not None,
        )
    result["boundary_probes"] = probes
    result["projection"] = metrics
    return result


def inside(point):
    u, v = point
    return 0 <= u < 288 and 0 <= v < 192


def report():
    data = load()
    return dict(
        route="R07-FBX",
        fixture="FX02",
        input_sha256=PIN,
        delivery="BLOCKED",
        relative=observe(data),
        embedded=observe(data["other"]["embedded"]),
    )


if __name__ == "__main__":
    print(json.dumps(report(), sort_keys=True, indent=2, allow_nan=False))
