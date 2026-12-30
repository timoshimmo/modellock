"""Frozen native film partition. One bounded Mitsuba process per region."""

from pathlib import Path
from functools import cache
import json
import os
import resource
import subprocess
import sys
import time
from harness.r12.region.run import worker, trial
from harness.r12.full.run import job, key, base, require

ENGINE = "mitsuba"
COUNT = 24
WIDTH, HEIGHT = 480, 180


@cache
def template():
    return json.dumps(job(), allow_nan=False)


def tile(index):
    require(type(index) is int and 0 <= index < COUNT)
    return dict(
        json.loads(template()),
        samples=128,
        seeds=[1300 + index],
        region=[index % 4 * WIDTH, index // 4 * HEIGHT, WIDTH, HEIGHT],
    )


def probe_job(index):
    from harness.r13.controls.run import OFFSETS

    require(type(index) is int and 0 <= index < len(OFFSETS))
    x, y = OFFSETS[index]
    return dict(
        json.loads(template()), samples=128, seeds=[914], region=[x, y, 120, 90]
    )


def validate(index, request, record, probe=False):
    require(key(request) == key(probe_job(index) if probe else tile(index)))
    x, y, w, h = request["region"]
    require(
        key(record["region"])
        == key(dict(full=[1920, 1080], offset=[x, y], crop=[w, h], samples=128))
    )
    observed = base.capture(request, ENGINE, record)
    prior = base.read(base.HERE / "evidence.json")["views"]["FX04A"][ENGINE]
    require(key(observed) == key(prior["capture"]))
    return observed


def receipt(folder, index, probe=False):
    request = base.read(folder / "job.json")
    validate(index, request, base.read(folder / "capture.json"), probe)
    require((folder / "worker.py").read_text() == worker(ENGINE))
    files = (
        "job.json",
        "worker.py",
        "capture.json",
        f"{request['seeds'][0]}.exr",
        "usage.json",
    )
    return {n: base.digest((folder / n).read_bytes()) for n in files}


def launch(root, index, probe=False):
    folder = root / str(index)
    folder.mkdir(mode=0o700)
    request = probe_job(index) if probe else tile(index)
    script = folder / "worker.py"
    script.write_text(worker(ENGINE))
    (folder / "job.json").write_text(json.dumps(request, allow_nan=False))
    env = dict(
        PATH="/usr/bin:/bin",
        TMPDIR=str(folder),
        HOME=str(folder),
        LC_ALL="C.UTF-8",
        OPENBLAS_NUM_THREADS="1",
        OMP_NUM_THREADS="1",
        PYTHONPATH=str(Path(os.environ["MI_DEPS"]).resolve(strict=True)),
    )
    cmd = [
        sys.executable,
        "-IS",
        trial.LAB / "lab09/limit.py",
        sys.executable,
        "-BS",
        script,
    ]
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
        job=key(request),
    )
    (folder / "usage.json").write_text(json.dumps(usage))
    with (folder / "receipt.json").open("x") as stream:
        json.dump(receipt(folder, index, probe), stream, sort_keys=True)
    print(index, usage["seconds"], flush=True)


if __name__ == "__main__":
    root = Path(sys.argv[1]).resolve()
    if sys.argv[2:] == ["probes"]:
        root.mkdir(mode=0o700)
        for index in range(3):
            launch(root, index, True)
    elif len(sys.argv) == 3:
        launch(root, int(sys.argv[2]))
    else:
        from concurrent.futures import ThreadPoolExecutor

        root.mkdir(mode=0o700)
        (root / "manifest.json").write_text(
            json.dumps([key(tile(i)) for i in range(COUNT)])
        )

        def lane(n):
            for index in range(n, COUNT, 2):
                subprocess.run(
                    [
                        sys.executable,
                        "-B",
                        "-m",
                        "harness.r13.native.run",
                        root,
                        str(index),
                    ],
                    check=True,
                )

        start = time.monotonic()
        with ThreadPoolExecutor(2) as pool:
            list(pool.map(lane, (0, 1)))
        (root / "elapsed.json").write_text(json.dumps(time.monotonic() - start))
