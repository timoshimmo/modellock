"""Compare the integrated radiance of an orthographic crop with a point-light oracle."""

from hashlib import sha256
import json
import math
import os
from pathlib import Path
import subprocess
import sys
import tempfile

import numpy as np
from harness.r7.render import trial

HERE = Path(__file__).resolve().parent
VERSIONS = {"cycles": "4.3.2", "mitsuba": "3.7.1"}


def config():
    _, job = trial.build()
    return dict(
        watts=job["watts"],
        rgb=job["light"],
        rho=0.5,
        distances=[1, 2],
        width=0.5,
        size=32,
        spp=64,
        seed=101,
    )


def reference(distance, width):
    """Mean reflected linear RGB over a square using its on-axis solid angle."""
    if not (
        math.isfinite(distance) and math.isfinite(width) and distance > 0 and width > 0
    ):
        raise ValueError("dimensions")
    half = width / 2
    omega = 4 * math.atan2(half**2, distance * math.sqrt(distance**2 + 2 * half**2))
    c = config()
    return (
        c["rho"]
        * omega
        / (math.pi * width**2)
        * np.asarray(c["rgb"])
        * c["watts"]
        / (4 * math.pi)
    )


def measure(pixels, distance):
    c = config()
    n = c["size"]
    if (
        pixels.shape != (n, n, 3)
        or pixels.dtype != np.float32
        or not np.isfinite(pixels).all()
        or pixels.min() <= 0
    ):
        raise ValueError("frame")
    stats = {}
    for key, data, width in (
        ("full", pixels, c["width"]),
        ("central", pixels[n // 4 : 3 * n // 4, n // 4 : 3 * n // 4], c["width"] / 2),
    ):
        observed = data.mean(axis=(0, 1), dtype=float)
        predicted = reference(distance, width)
        stats[key] = dict(
            measured=observed.tolist(),
            predicted=predicted.tolist(),
            relative_error=(observed / predicted - 1).tolist(),
        )
    return dict(
        sha256=sha256(pixels.astype("<f4").tobytes()).hexdigest(), regions=stats
    )


def run(folder, engine):
    import OpenEXR

    folder.mkdir(mode=0o700)
    cfg = config()
    data = json.dumps(cfg, allow_nan=False)
    (folder / "config.json").write_text(data)
    env = dict(
        PATH="/usr/bin:/bin",
        HOME=str(folder),
        TMPDIR=str(folder),
        LC_ALL="C.UTF-8",
        OPENBLAS_NUM_THREADS="1",
        OMP_NUM_THREADS="1",
    )
    cmd = [sys.executable, "-IS", trial.LAB / "lab09/limit.py"]
    if engine == "cycles":
        cmd += [
            "/usr/bin/blender",
            "-b",
            "--factory-startup",
            "--disable-autoexec",
            "-t",
            "2",
            "--python-exit-code",
            "1",
            "-P",
            HERE / "worker.py",
            "--",
            engine,
        ]
    else:
        env["PYTHONPATH"] = str(Path(os.environ["MI_DEPS"]).resolve(strict=True))
        cmd += [sys.executable, "-BS", HERE / "worker.py", engine]
    subprocess.run(cmd, cwd=folder, env=env, timeout=120, check=True, stdout=sys.stderr)
    version = (folder / "version").read_text()
    if version != VERSIONS[engine] or (folder / "config.json").read_text() != data:
        raise ValueError("version or job")
    frames = {}
    for d in cfg["distances"]:
        pixels = OpenEXR.File(str(folder / f"{d}.exr")).channels()["RGB"].pixels
        frames[str(d)] = measure(pixels, d)
    if frames["1"]["sha256"] == frames["2"]["sha256"]:
        raise ValueError("reused frame")
    return dict(version=version, frames=frames)


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as work:
        engines = {e: run(Path(work) / e, e) for e in VERSIONS}
        print(
            json.dumps(
                dict(config=config(), engines=engines, delivery="BLOCKED"),
                indent=2,
                sort_keys=True,
                allow_nan=False,
            )
        )
