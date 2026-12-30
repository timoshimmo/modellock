"""Synthetic FX04 texture residency control. No scene ingress."""

from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time
import numpy as np
from PIL import Image
from harness.r7.render import trial

HERE = Path(__file__).resolve().parent
VERSIONS = {"cycles": "4.3.2", "mitsuba": "3.7.1"}
CFG = dict(
    side=2048,
    frame=128,
    positions=[[-1, 1, 0], [1, 1, 0], [-1, -1, 0], [1, -1, 0]],
    seed=811,
    spp=2,
)


def build(folder):
    rows = []
    for i in range(4):
        y, x = np.indices((16, 16))
        tiles = np.stack(
            [x * 16 + 4, y * 16 + 4, ((3 * x + 5 * y + 7 * i) % 16) * 16 + 4], axis=-1
        ).astype(np.uint8)
        data = tiles.repeat(128, axis=0).repeat(128, axis=1)
        path = folder / f"{i}.png"
        Image.fromarray(data).save(path)
        rows.append(
            dict(
                decoded=sha256(data.tobytes()).hexdigest(),
                png=sha256(path.read_bytes()).hexdigest(),
            )
        )
    return rows


def check(folder, rows):
    if len(rows) != 4 or len(set(row["decoded"] for row in rows)) != 4:
        raise ValueError("texture inventory")
    for i, row in enumerate(rows):
        path = folder / f"{i}.png"
        if (
            path.is_symlink()
            or not path.is_file()
            or sha256(path.read_bytes()).hexdigest() != row["png"]
        ):
            raise ValueError("texture custody")


def measure(pixels):
    if (
        pixels.shape != (128, 128, 3)
        or pixels.dtype != np.float32
        or not np.isfinite(pixels).all()
        or pixels.min() < 0
        or pixels.max() > 1
    ):
        raise ValueError("frame")
    y, x = np.indices((128, 128))
    panel = 2 * (y // 64) + x // 64
    u, v = (x % 64) // 4, (y % 64) // 4
    predicted = np.stack(
        [16 * u + 4, 16 * v + 4, 16 * ((3 * u + 5 * v + 7 * panel) % 16) + 4], axis=-1
    )
    residual = abs(pixels.astype(float) * 255 - predicted)
    return dict(
        sha256=sha256(pixels.astype("<f4").tobytes()).hexdigest(),
        max_code_error=float(residual.max()),
        changed_pixels=int((residual > 0.5).any(axis=2).sum()),
    )


def run(folder, engine, rows):
    import OpenEXR

    check(folder, rows)
    payload = json.dumps(CFG)
    (folder / "job.json").write_text(payload)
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
    begin = time.monotonic()
    subprocess.run(cmd, cwd=folder, env=env, timeout=180, check=True, stdout=sys.stderr)
    usage = dict(
        seconds=time.monotonic() - begin,
        peak_rss_kib=int((folder / "usage").read_text()),
    )
    result = json.loads((folder / "readback.json").read_bytes())
    if (
        result
        != dict(version=VERSIONS[engine], decoded=[row["decoded"] for row in rows])
        or (folder / "job.json").read_text() != payload
    ):
        raise ValueError("renderer readback")
    check(folder, rows)
    result["frame"] = measure(
        OpenEXR.File(str(folder / "frame.exr")).channels()["RGB"].pixels
    )
    if result["frame"]["changed_pixels"]:
        raise ValueError("texture registration")
    return result, usage


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as work:
        root = Path(work)
        timings = {}
        engines = {}
        for engine in VERSIONS:
            folder = root / engine
            folder.mkdir()
            assets = build(folder)
            engines[engine], timings[engine] = run(folder, engine, assets)
        print(
            json.dumps(
                dict(config=CFG, assets=assets, engines=engines, delivery="BLOCKED"),
                indent=2,
                sort_keys=True,
                allow_nan=False,
            )
        )
        if len(sys.argv) > 1:
            with Path(sys.argv[1]).open("x") as out:
                print(json.dumps(timings, indent=2, sort_keys=True), file=out)
