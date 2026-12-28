"""Independent E07 box and pose diagnostics for the synthetic metre/Z-up jobs.

No mesh connectivity or source route is available for a Lab 07/08 verdict.
Axis-aligned extrema cannot rule out interior, topology or winding changes.
"""

from hashlib import sha256
import json

import numpy as np


# Absolute screening margins for the lab's small single-precision scenes only.
PROFILE = {"id": "LAB09-boxes-v1", "metres": 1e-5, "basis": 1e-6, "degrees": 1e-4}


def _numbers(value, shape):
    a = np.asarray(value)
    if a.shape != shape or a.dtype.kind not in "iuf" or not np.isfinite(a).all():
        raise ValueError("Invalid numeric evidence")
    return a.astype(float)


def _bounds(boxes, bounds):
    expected = {}
    for box in boxes:
        name = box["id"]
        if not isinstance(name, str) or not name or name in expected:
            raise ValueError("Missing or ambiguous object ID")
        center = _numbers(box["center"], (3,))
        half = _numbers(box["size"], (3,)) / 2
        if (half <= 0).any():
            raise ValueError("Invalid source dimensions")
        expected[name] = np.stack((center - half, center + half))
    if not expected or not isinstance(bounds, dict):
        raise ValueError("Missing inventory")
    delta = {}
    for key in expected.keys() & bounds.keys():
        actual = _numbers(bounds[key], (2, 3))
        if (actual[0] >= actual[1]).any():
            raise ValueError("Invalid observed extents")
        delta[key] = float(np.max(np.abs(expected[key] - actual)))
    unmatched = len(expected.keys() ^ bounds.keys())
    moved = sorted(key for key, d in delta.items() if d > PROFILE["metres"])
    return dict(
        bounds_status="DIFFERENT" if moved or unmatched else "MATCH",
        max_bounds_m=max(delta.values(), default=None),
        ids_unmatched=unmatched,
        ids_compared=len(delta),
        bounds_outliers=len(moved),
        first_outlier=next(iter(moved), None),
    )


def _unit(v):
    length = np.linalg.norm(v)
    if length == 0 or not np.isfinite(length):
        raise ValueError("Undefined camera basis")
    return v / length


def _camera(camera, result, engine):
    eye = _numbers(camera["eye"], (3,))
    forward = _unit(_numbers(camera["target"], (3,)) - eye)
    right = _unit(np.cross(forward, [0.0, 0.0, 1.0]))
    up = np.cross(right, forward)
    # Blender X right, -Z forward. Mitsuba X left, +Z forward.
    sign = {"cycles": 1, "mitsuba": -1}[engine]
    expected = np.column_stack((sign * right, up, -sign * forward))
    sensor = _numbers(result["sensor"], (4, 4))
    if not np.array_equal(sensor[3], [0, 0, 0, 1]):
        raise ValueError("Non-affine camera matrix")
    max_basis = float(np.max(np.abs(sensor[:3, :3] - expected)))
    max_eye = float(np.max(np.abs(sensor[:3, 3] - eye)))
    target = float(_numbers(camera["fov"], ()))
    actual = float(_numbers(result["fov"], ()))
    if not (0 < target < 180 and 0 < actual < 180):
        raise ValueError("Invalid horizontal field of view")
    fov = abs(target - actual)
    ok = (
        max_basis <= PROFILE["basis"]
        and max_eye <= PROFILE["metres"]
        and fov <= PROFILE["degrees"]
    )
    return dict(
        camera_status="MATCH" if ok else "DIFFERENT",
        max_eye_m=max_eye,
        max_basis=max_basis,
        fov_error_deg=fov,
    )


def verify_job(job: dict, result: dict, engine: str) -> dict:
    """Compare an exact job's expected boxes and pose to worker observations."""
    report = dict(
        baseline_sha256=None,
        profile=PROFILE.copy(),
        bounds_status="BLOCKED",
        camera_status="BLOCKED",
        max_bounds_m=None,
        max_eye_m=None,
        max_basis=None,
        fov_error_deg=None,
        lab08="NOT_RUN",
        eligibility="BLOCKED",
    )
    if engine not in ("cycles", "mitsuba"):
        return report
    try:
        raw = json.dumps(job, sort_keys=True, separators=(",", ":"), allow_nan=False)
        report["baseline_sha256"] = sha256(raw.encode()).hexdigest()
    except (ValueError, TypeError):
        return report
    with np.errstate(over="raise", invalid="raise"):
        try:
            report.update(_bounds(job["boxes"], result["bounds"]))
        except (KeyError, ValueError, TypeError, ArithmeticError):
            report["bounds_issue"] = "Missing, malformed or ambiguous box evidence"
        try:
            report.update(_camera(job["camera"], result, engine))
        except (KeyError, ValueError, TypeError, ArithmeticError):
            report["camera_issue"] = "Missing or invalid camera evidence"
    return report
