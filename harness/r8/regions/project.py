"""Independent pixel-centre visibility for the one local FX02 diagnostic view."""

import json
from hashlib import sha256
from pathlib import Path
import numpy as np

LAB = Path(__file__).resolve().parents[2]
PINS = {
    "r6/oracle": "cdb5ce6d0a37919e598d7ba199aa2f0822a50699550b3e37cc2058c57d119a76",
    "r7/ifc": "36a25eb8018753210da3be9ab68046f1c6f56f1a2ee231278442209dc78bbc12",
    "r7/render": "5615dce0750bad73943bf66cbe26290070c1b426c17893f95997cf856ebccdda",
}


def require(ok):
    if not ok:
        raise ValueError("blocked visibility evidence")


def read(key):
    raw = (LAB / key / "evidence.json").read_bytes()
    require(sha256(raw).hexdigest() == PINS[key])
    return json.loads(raw)


def inputs():
    return (
        read("r6/oracle")["designs"]["FX02"],
        read("r7/ifc")["FX02"]["meshes"],
        read("r7/render")["bounds"],
    )


def validate(design, meshes, bounds):
    # Numeric type is part of the contract. bool and float compare equal in Python.
    for current, original in zip((design, meshes, bounds), inputs(), strict=True):
        require(
            json.dumps(current, sort_keys=True, allow_nan=False)
            == json.dumps(original, sort_keys=True, allow_nan=False)
        )
    require(set(meshes) == set(bounds) == set(design["inventory"]["solids"]))


def triangles(eye, directions, mesh, clip):
    """Two-sided ray/triangle intersections with axial depth parameter."""
    v = np.asarray(mesh["vertices"], dtype=np.float64)
    best = np.full(directions[0].shape, np.inf)

    def dot(vector):
        return (
            vector[0] * directions[0]
            + vector[1] * directions[1]
            + vector[2] * directions[2]
        )

    for a, b, c in v[np.asarray(mesh["faces"])]:
        ab, ac, s = b - a, c - a, eye - a
        normal = np.cross(ab, ac)
        require(np.any(normal))
        det = -dot(normal)
        # Homogeneous barycentric coordinates avoid rounding to the wrong side of a shared edge.
        sign = np.sign(det)
        u = dot(np.cross(ac, s)) * sign
        w = dot(np.cross(s, ab)) * sign
        t = np.divide(normal @ s, det, out=np.full_like(best, np.inf), where=det != 0)
        hit = (
            (u >= 0)
            & (w >= 0)
            & (u + w <= np.abs(det))
            & (t >= clip[0])
            & (t <= clip[1])
        )
        np.minimum(best, t, where=hit, out=best)
    return best


def boxes(eye, directions, bounds, clip):
    """Independent reference from exact design bounds by slab intersection."""
    # Separate derivation for the locked 14 mm, axis-aligned 36 × 24 view.
    # Keep mm offsets integral through the division to preserve exact depth ties.
    rows, cols = np.indices((192, 288))
    slopes = (2 * cols - 287, np.full_like(cols, 224), 191 - 2 * rows)
    origin = (3000, 650, 1500)
    first, second = [
        [(round(edge[i] * 1000) - origin[i]) * 224 / slopes[i] / 1000 for i in range(3)]
        for edge in bounds
    ]
    near = np.minimum(first, second).max(axis=0)
    far = np.maximum(first, second).min(axis=0)
    depth = np.where(near >= clip[0], near, far)
    return np.where(
        (near <= far) & (depth >= clip[0]) & (depth <= clip[1]), depth, np.inf
    )


def project(design, meshes, bounds):
    validate(design, meshes, bounds)
    camera = design["camera"]["Primary"]
    eye = np.asarray(design["points"][camera["eye"]]) / 1000
    forward = np.asarray(design["points"][camera["target"]]) / 1000 - eye
    forward /= np.linalg.norm(forward)
    right = np.cross(forward, [0, 0, 1])
    right /= np.linalg.norm(right)
    up = np.cross(right, forward)
    width, height = camera["sensor_mm"]
    y, x = np.indices((192, 288))
    rays = np.array(
        [
            forward[i]
            + (
                right[i] * ((x + 0.5) / 288 - 0.5) * width
                + up[i] * (0.5 - (y + 0.5) / 192) * height
            )
            / camera["lens_mm"]
            for i in range(3)
        ]
    )
    require(np.all(rays != 0))
    clip = (camera["near_mm"] / 1000, camera["far_mm"] / 1000)
    names = sorted(meshes)

    def first_hit(fn, inventory):
        depths = np.stack([fn(eye, rays, inventory[name], clip) for name in names])
        nearest = depths.min(axis=0)
        require(np.all(np.isfinite(nearest)))
        ties = (depths == nearest).sum(axis=0) != 1
        return np.where(ties, "unresolved", np.array(names)[depths.argmin(axis=0)])

    result = first_hit(triangles, meshes)
    reference = first_hit(boxes, bounds)
    result[result != reference] = "unresolved"
    return result


def labels():
    return project(*inputs())


def report():
    image = labels()
    return dict(
        delivery="BLOCKED",
        inputs=PINS,
        shape=list(image.shape),
        counts={
            name: int(np.sum(image == name))
            for name in sorted(inputs()[1]) + ["unresolved"]
        },
        mask_sha256=sha256(image.astype("S16").tobytes()).hexdigest(),
        unresolved=int(np.sum(image == "unresolved")),
    )


if __name__ == "__main__":
    print(json.dumps(report(), sort_keys=True, indent=2))
