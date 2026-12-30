"""Generate only the two fixed R11 lanes in private scratch."""

from hashlib import sha256
from pathlib import Path
import json
import random
import subprocess
import sys
from harness.r10.views.run import launch, adapter
from harness.r10.views.scenes import VIEWS, ENGINES, scene, key
from harness.r10.views.report import read, capture

PAIRED = VIEWS[:-1]
SEEDS = (711, 712)
FILES = (
    "job.json",
    "worker.py",
    "chart.png",
    "roughness.png",
    "capture.json",
    "usage.json",
)


def require(ok):
    if not ok:
        raise ValueError("preview evidence mismatch")


def job_for(view, seed):
    require(view in PAIRED and seed in (710, *SEEDS) and type(seed) is int)
    return dict(scene(view), seeds=[seed])


def schedule(seed):
    require(seed in SEEDS)
    rng = random.Random(seed)
    return [(v, e) for v in PAIRED for e in rng.sample(ENGINES, 2)]


def receipt(folder, view, engine, seed):
    job = job_for(view, seed)
    require(key(read(folder / "job.json")) == key(job))
    require((folder / "worker.py").read_text() == adapter(engine))
    capture(job, engine, read(folder / "capture.json"))
    usage = read(folder / "usage.json")
    require(
        usage["engine"] == engine
        and usage["job"] == key(job)
        and 0 < usage["seconds"] < 540
        and usage["peak_rss_kib"] > 0
    )
    files = (*FILES, f"{seed}.exr")
    return {name: sha256((folder / name).read_bytes()).hexdigest() for name in files}


def main(root, seed, arm):
    lane = root / str(seed)
    pairs = schedule(seed)
    jobs = {v: key(job_for(v, seed)) for v in PAIRED}
    if not arm:
        lane.mkdir(mode=0o700, parents=True)
        (lane / "jobs.json").write_text(json.dumps(jobs, sort_keys=True))
        for v, e in pairs:
            subprocess.run(
                [
                    sys.executable,
                    "-B",
                    "-m",
                    "harness.r11.preview.run",
                    root,
                    str(seed),
                    v,
                    e,
                ],
                check=True,
            )
            require(
                sum(p.stat().st_size for p in lane.rglob("*") if p.is_file()) < 1 << 30
            )
    else:
        v, e = arm
        require((v, e) in pairs and read(lane / "jobs.json") == jobs)
        folder = lane / v / e
        launch(folder, job_for(v, seed), e)
        row = receipt(folder, v, e, seed)
        with (folder / "receipt.json").open("x") as stream:
            json.dump(row, stream, sort_keys=True)


if __name__ == "__main__":
    main(Path(sys.argv[1]).resolve(), int(sys.argv[2]), sys.argv[3:])
