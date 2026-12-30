"""One fresh process per two-seed batch. No input model argument."""

import json
from pathlib import Path
import resource
import sys
import time
from harness.r7.assurance.bind import bind, inputs
from harness.r7.render import trial


def launch(root, engine, spp):
    if engine not in ("cycles", "mitsuba") or spp not in (24, 192):
        raise ValueError("profile")
    job = bind(*inputs())
    job["samples"] = spp
    start = time.monotonic()
    folder = root / str(spp) / engine
    with_timeout(engine, job, folder)
    elapsed = time.monotonic() - start
    usage = resource.getrusage(resource.RUSAGE_CHILDREN)
    (folder / "usage.json").write_text(
        json.dumps(
            dict(seconds=elapsed, peak_rss_kib=usage.ru_maxrss, engine=engine, spp=spp)
        )
    )


def with_timeout(engine, job, folder):
    import os
    import subprocess

    folder.mkdir(mode=0o700, parents=True)
    trial.assets(folder)
    cmd = [sys.executable, "-IS", trial.LAB / "lab09/limit.py"]
    env = dict(
        HOME=str(folder),
        TMPDIR=str(folder),
        PATH="/usr/bin:/bin",
        LC_ALL="C.UTF-8",
        OMP_NUM_THREADS="1",
        OPENBLAS_NUM_THREADS="1",
    )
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
            trial.HERE / "cycles.py",
        ]
    else:
        env["PYTHONPATH"] = str(Path(os.environ["MI_DEPS"]).resolve(strict=True))
        cmd += [sys.executable, "-BS", trial.HERE / "mits.py"]
    raw = json.dumps(job, allow_nan=False)
    (folder / "job.json").write_text(raw)
    with (folder / "log").open("xb") as log:
        subprocess.run(
            cmd,
            cwd=folder,
            env=env,
            stdout=log,
            stderr=subprocess.STDOUT,
            check=True,
            timeout=540,
        )
    if (folder / "job.json").read_text() != raw:
        raise ValueError("drift")
    trial.check(job, engine, json.loads((folder / "capture.json").read_text()))


if __name__ == "__main__":
    launch(Path(sys.argv[1]).resolve(), sys.argv[2], int(sys.argv[3]))
