"""Compare linear reflected and transmitted fractions with the incoherent slab solution."""

from hashlib import sha256
import json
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
    return dict(
        cases={"1.5": [1.5, True], "2.0": [2.0, True], "unlit_top": [1.5, False]},
        width=0.5,
        size=32,
        spp=128,
        seed=101,
    )


def reference(ior):
    if type(ior) not in (float, int) or not np.isfinite(ior) or ior <= 1:
        raise ValueError("IOR")
    r = ((ior - 1) / (ior + 1)) ** 2
    return np.array([2 * r / (1 + r), 0, (1 - r) / (1 + r)])


def measure(pixels, ior, top):
    n = config()["size"]
    if (
        pixels.shape != (n, n, 3)
        or pixels.dtype != np.float32
        or not np.isfinite(pixels).all()
        or pixels.min() < 0
        or pixels[:, :, 1].any()
    ):
        raise ValueError("invalid slab frame")
    observed = pixels.mean(axis=(0, 1), dtype=float)
    if observed[2] <= 0 or bool(observed[0]) != top:
        raise ValueError("missing response")
    predicted = reference(ior)
    if not top:
        predicted[0] = 0
    return dict(
        sha256=sha256(pixels.astype("<f4").tobytes()).hexdigest(),
        measured=observed.tolist(),
        predicted=predicted.tolist(),
        residual=(observed - predicted).tolist(),
        sum_error=float(observed.sum() - predicted.sum()),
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
    for case, (ior, top) in cfg["cases"].items():
        pixels = OpenEXR.File(str(folder / f"{case}.exr")).channels()["RGB"].pixels
        frames[case] = measure(pixels, ior, top)
    if len({frame["sha256"] for frame in frames.values()}) != len(cfg["cases"]):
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
