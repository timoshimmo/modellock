"""Analytic primary-ray guides only for the pinned, axis-aligned R7 room."""

import numpy as np
from harness.r8.regions.project import labels
from harness.r9.detail.run import reference


def cast(job, dx, dy):
    y, x = np.indices((192, 288))
    eye = np.array(job["eye"])
    rays = np.stack(
        [(x + dx - 144) / 112, np.ones_like(x), (96 - y - dy) / 112], axis=-1
    )
    depth = np.full(y.shape, np.inf)
    ids = np.full(y.shape, "", dtype="U16")
    albedo = np.zeros_like(rays)
    normal = np.zeros_like(rays)
    for name, obj in job["objects"].items():
        if name == "chart":
            continue
        vertices = np.array(obj["vertices"])
        a, b = [(edge - eye) / rays for edge in (vertices.min(0), vertices.max(0))]
        near = np.minimum(a, b)
        distance = near.max(-1)
        hit = (
            (distance >= 0.1)
            & (distance <= 10)
            & (distance <= np.maximum(a, b).min(-1))
            & (distance < depth)
        )
        depth[hit] = distance[hit]
        ids[hit] = name.replace("_", ".")
        normal[hit] = -np.sign(rays[hit]) * np.eye(3)[near[hit].argmax(-1)]
        albedo[hit] = job["swatches"][obj["material"]]["color"]
    if not np.isfinite(depth).all():
        raise ValueError("uncovered pixel")
    # Rear wall front is the 6 by 3.2 m UV chart. Top image row has v=1.
    chart = ids == "rear"
    p = eye + depth[chart, None] * rays[chart]
    u, v = np.floor(
        np.clip(np.stack([p[:, 0] / 6, 1 - p[:, 2] / 3.2]) * 8, 0, 7)
    ).astype(int)
    codes = np.stack([32 * u, 32 * v, 255 * ((u + v) % 2)], axis=-1) / 255
    albedo[chart] = np.where(
        codes <= 0.04045, codes / 12.92, ((codes + 0.055) / 1.055) ** 2.4
    )
    return ids, albedo, normal


def guides():
    job = reference()
    ids = labels()
    resolved = ids != "unresolved"
    if (ids[resolved] != cast(job, 0.5, 0.5)[0][resolved]).any():
        raise ValueError("projection disagreement")
    edge = np.zeros_like(resolved)
    for a, b in [(np.s_[:-1, :], np.s_[1:, :]), (np.s_[:, :-1], np.s_[:, 1:])]:
        transition = (ids[a] != ids[b]) & resolved[a] & resolved[b]
        edge[a] |= transition
        edge[b] |= transition
    samples = [cast(job, x, y)[1:] for x in (0.25, 0.75) for y in (0.25, 0.75)]
    albedo, normal = np.mean(samples, axis=0)
    return albedo, normal, edge
