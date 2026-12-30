"""Native region workers derived from R10's fixed local scene."""

from pathlib import Path
import json
import os
import resource
import subprocess
import sys
import time

from harness.r10.views.run import adapter, trial
from harness.r10.views.scenes import ENGINES, key, scene


def job(seed=812):
    if type(seed) is not int or seed not in (812, 813):
        raise ValueError("diagnostic seed")
    return dict(
        scene("FX04A"),
        resolution=[1920, 1080],
        samples=128,
        seeds=[seed],
        region=[870, 270, 180, 135],
    )


CYCLES = """
x,y,w,h=job["region"]
W,H=job["resolution"]
r=s.render
r.use_border=True
r.use_crop_to_border=True
r.border_min_x=x/W
r.border_max_x=(x+w)/W
r.border_min_y=1-(y+h)/H
r.border_max_y=1-y/H

def settings():
    return dict(full=[r.resolution_x,r.resolution_y],scale=r.resolution_percentage,active=r.use_border,crop=r.use_crop_to_border,
                bounds=[r.border_min_x,r.border_min_y,r.border_max_x,r.border_max_y],
                samples=s.cycles.samples,aspect=[r.pixel_aspect_x,r.pixel_aspect_y])
"""

MITSUBA = """
x,y,w,h=job["region"]
spec["sensor"]["film"].update(crop_offset_x=x,crop_offset_y=y,crop_width=w,crop_height=h)
spec["sensor"]["sampler"]=dict(type="independent",sample_count=job["samples"])

def settings():
    film=sensor.film()
    return dict(full=list(film.size()),offset=list(film.crop_offset()),
                crop=list(film.crop_size()), samples=sensor.sampler().sample_count())
"""


def worker(engine):
    code = adapter(engine)
    anchor, extra = {
        "cycles": ("def capture():", CYCLES),
        "mitsuba": ("world = mi.load_dict", MITSUBA),
    }[engine]
    token = "        objects=shapes,"
    if code.count(anchor) != 1 or code.count(token) != 1:
        raise ValueError("adapter drift")
    return code.replace(anchor, extra + anchor).replace(
        token, token + "\n        region=settings(),"
    )


def launch(root, engine, seed=812):
    if engine not in ENGINES:
        raise ValueError("engine")
    folder = root / engine
    folder.mkdir(mode=0o700, parents=True)
    script = folder / "worker.py"
    script.write_text(worker(engine))
    (folder / "job.json").write_text(json.dumps(job(seed), allow_nan=False))
    env = dict(
        PATH="/usr/bin:/bin",
        TMPDIR=str(folder),
        HOME=str(folder),
        LC_ALL="C.UTF-8",
        OMP_NUM_THREADS="1",
        OPENBLAS_NUM_THREADS="1",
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
            script,
        ]
    else:
        env["PYTHONPATH"] = str(Path(os.environ["MI_DEPS"]).resolve(strict=True))
        cmd += [sys.executable, "-BS", script]
    start = time.monotonic()
    with (folder / "log").open("xb") as log:
        subprocess.run(
            cmd,
            cwd=folder,
            env=env,
            timeout=540,
            check=True,
            stdout=log,
            stderr=subprocess.STDOUT,
        )
    usage = dict(
        seconds=time.monotonic() - start,
        peak_rss_kib=resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss,
        engine=engine,
        job=key(job(seed)),
    )
    (folder / "usage.json").write_text(json.dumps(usage))


if __name__ == "__main__":
    launch(
        Path(sys.argv[1]).resolve(),
        sys.argv[2],
        int(sys.argv[3]) if len(sys.argv) == 4 else 812,
    )
