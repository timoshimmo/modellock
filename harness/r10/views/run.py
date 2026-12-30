"""Run each generated scene in a fresh limited process."""

from pathlib import Path
import hashlib
import json
import os
import random
import resource
import subprocess
import sys
import time
from harness.r7.render import trial
from harness.r10.views.scenes import VIEWS, ENGINES, scene, key

CY = """
for position in job["extras"]:
    extra = obj.copy()
    extra.location = position
    s.collection.objects.link(extra)
if job["sky"]:
    s.world = bpy.data.worlds.new("Sky")
    s.world.color = [job["sky"]]*3
"""
MI = """
for i, position in enumerate(job["extras"]):
    spec[f"fill{i}"] = dict(spec["lamp"],position=position)
if job["sky"]:
    spec["sky"] = dict(type="constant",radiance=dict(type="rgb",value=[job["sky"]]*3))
"""


def adapter(engine):
    name, pin, anchor, code = {
        "cycles": (
            "cycles.py",
            "c8ed051abcff77027ce87a372dd6cfabfdf7ee1270dbf398ab04b40889f60149",
            "camera = bpy.data.cameras.new",
            CY,
        ),
        "mitsuba": (
            "mits.py",
            "ca27d2a614fcfe75147d3471bfadac1126188d0f0a4a1915cb2bd65086721dbf",
            "world = mi.load_dict",
            MI,
        ),
    }[engine]
    raw = (trial.HERE / name).read_bytes()
    if hashlib.sha256(raw).hexdigest() != pin or raw.decode().count(anchor) != 1:
        raise ValueError("adapter drift")
    return raw.decode().replace(anchor, code + anchor)


def schedule():
    rng = random.Random(10)
    for view in VIEWS:
        for engine in rng.sample(ENGINES, 2):
            yield view, engine


def launch(folder, job, engine):
    folder.mkdir(mode=0o700, parents=True)
    trial.assets(folder)
    worker = folder / "worker.py"
    worker.write_text(adapter(engine))
    (folder / "job.json").write_text(json.dumps(job, allow_nan=False))
    env = dict(
        HOME=str(folder),
        TMPDIR=str(folder),
        PATH="/usr/bin:/bin",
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
            worker,
        ]
    else:
        env["PYTHONPATH"] = str(Path(os.environ["MI_DEPS"]).resolve(strict=True))
        cmd += [sys.executable, "-BS", worker]
    start = time.monotonic()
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
    usage = dict(
        seconds=time.monotonic() - start,
        peak_rss_kib=resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss,
        job=key(job),
        engine=engine,
    )
    (folder / "usage.json").write_text(json.dumps(usage))
    print(job["view"], engine, usage["seconds"], flush=True)


if __name__ == "__main__":
    root = Path(sys.argv[1]).resolve()
    if len(sys.argv) == 2:
        root.mkdir(mode=0o700)
        (root / "manifest.json").write_text(
            json.dumps({v: key(scene(v)) for v in VIEWS})
        )
        for view, engine in schedule():
            subprocess.run(
                [
                    sys.executable,
                    "-B",
                    "-m",
                    "harness.r10.views.run",
                    root,
                    view,
                    engine,
                ],
                check=True,
            )
    else:
        view, engine = sys.argv[2:]
        job = scene(view)
        if key(job) != json.loads((root / "manifest.json").read_bytes())[view]:
            raise ValueError("job drift")
        launch(root / view / engine, job, engine)
