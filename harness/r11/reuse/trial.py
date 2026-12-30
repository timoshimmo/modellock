"""One local Mitsuba scene, two locked views. No cross-job cache."""

import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import numpy as np
from harness.r10.views import report as base
from harness.r10.views.scenes import scene, key
from harness.r10.views.run import adapter
from harness.r11.preview.run import require

HERE = Path(__file__).resolve().parent
ENGINE = "mitsuba"
VERSION = "3.7.1"
ROUTE = ("FX04A", "FX04B", "FX04A")


def shared(job, version=VERSION):
    require(
        job["view"] in ROUTE and not any(m["texture"] for m in job["swatches"].values())
    )
    content = {k: v for k, v in job.items() if k not in ("eye", "target", "view")}
    return key(
        dict(
            engine=ENGINE,
            version=version,
            adapter=base.digest(adapter(ENGINE).encode()),
            scene=content,
        )
    )


def validate(jobs):
    require(len(jobs) == 3 and len({shared(j) for j in jobs}) == 1)
    for job, view in zip(jobs, ROUTE, strict=True):
        require(key(job) == key(scene(view)))


def worker():
    build, sep, _ = adapter(ENGINE).partition("before = capture()")
    require(sep and "mi.render(" not in build)
    return build + (HERE / "switch.py.inc").read_text()


def trial(folder):
    import OpenEXR

    jobs = [scene(v) for v in ROUTE]
    validate(jobs)
    (folder / "job.json").write_text(json.dumps(jobs[0]))
    (folder / "views.json").write_text(json.dumps(jobs))
    script = folder / "worker.py"
    script.write_text(worker())
    env = dict(
        PATH="/usr/bin:/bin",
        HOME=str(folder),
        TMPDIR=str(folder),
        LC_ALL="C.UTF-8",
        OPENBLAS_NUM_THREADS="1",
        OMP_NUM_THREADS="1",
        PYTHONPATH=str(Path(os.environ["MI_DEPS"]).resolve(strict=True)),
    )
    cmd = [
        sys.executable,
        "-IS",
        base.trial.LAB / "lab09/limit.py",
        sys.executable,
        "-BS",
        script,
    ]
    subprocess.run(cmd, cwd=folder, env=env, check=True, timeout=360)
    require(key(base.read(folder / "views.json")) == key(jobs))
    captures = base.read(folder / "captures.json")
    results = []
    for i, (job, record) in enumerate(zip(jobs, captures, strict=True)):
        view = job["view"]
        capture = base.capture(job, ENGINE, record)
        reference = base.read(base.HERE / "evidence.json")["views"][view][ENGINE]
        require(key(capture) == key(reference["capture"]))
        pixels = OpenEXR.File(str(folder / f"{i}.exr")).channels()["RGB"].pixels
        require(
            pixels.dtype == np.float16
            and pixels.shape == (360, 640, 3)
            and np.isfinite(pixels).all()
        )
        digest = base.digest(pixels.astype("<f2").tobytes())
        results.append(
            dict(
                view=view,
                job=key(job),
                capture=key(capture),
                rgb16=digest,
                cold_match=digest == reference["rgb16"],
            )
        )
    return dict(
        delivery="BLOCKED",
        scene=shared(jobs[0]),
        worker=base.digest(script.read_bytes()),
        runs=results,
    )


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as root:
        print(json.dumps(trial(Path(root)), sort_keys=True, indent=2))
