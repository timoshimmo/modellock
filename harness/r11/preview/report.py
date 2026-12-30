"""Evaluate a fixed seed split on the five generated R10 views."""

from pathlib import Path
import json
import os
import sys
import time
import numpy as np
from PIL import Image
from harness.r10.views import report as base
from harness.r11.preview.run import (
    ENGINES,
    PAIRED,
    SEEDS,
    job_for,
    key,
    read,
    receipt,
    require,
    schedule,
)

HERE = Path(__file__).resolve().parent
ALL = (710, *SEEDS)
ASSETS = {
    "chart.png": "59a1a6010c247831954a017bf1851c31f4877d86e30393117e3fd7846986f9d7",
    "roughness.png": "519ad06afa8f489f6ce3dcdb9844d08011c9d10168b5fed0588fc8aff2ba57d4",
}


def tile(plate, view, engine):
    row, col = PAIRED.index(view), ENGINES.index(engine)
    require(plate.shape == (1800, 1280, 3) and plate.dtype == np.uint8)
    return plate[360 * row : 360 * (row + 1), 640 * col : 640 * (col + 1)]


def plates():
    prior = read(base.HERE / "evidence.json")
    result = {}
    for name in ("raw", "filtered"):
        path = base.HERE / (name + ".png")
        require(base.digest(path.read_bytes()) == prior["plates"][name])
        result[name] = np.array(Image.open(path))
    return result


def scores(raw, single, pooled, target):
    for a in (raw, single, pooled, target):
        require(a.shape == (360, 640, 3) and a.dtype == np.uint8)
    return {
        name: base.compare(candidate, target)
        for name, candidate in (("raw", raw), ("single", single), ("pooled", pooled))
    }


def collect(folder, view, engine, seed):
    job = job_for(view, seed)
    prior = read(base.HERE / "evidence.json")["views"][view][engine]
    if seed != 710:
        expected = read(folder / "receipt.json")
        require(receipt(folder, view, engine, seed) == expected)
    else:
        require(key(read(folder / "job.json")) == key(job) == prior["job"])
    for name, digest in ASSETS.items():
        require(base.digest((folder / name).read_bytes()) == digest)
    require(base.digest((folder / "worker.py").read_bytes()) == prior["worker"])
    observed = base.capture(job, engine, read(folder / "capture.json"))
    require(key(observed) == key(prior["capture"]))
    import OpenEXR

    pixels = OpenEXR.File(str(folder / f"{seed}.exr")).channels()["RGB"].pixels
    require(pixels.dtype == np.float16 and pixels.shape == (360, 640, 3))
    require(np.isfinite(pixels).all() and pixels.min() >= 0 and pixels.any())
    digest = base.digest(pixels.astype("<f2").tobytes())
    if seed == 710:
        require(digest == prior["rgb16"])
    if (HERE / "evidence.json").exists():
        pin = read(HERE / "evidence.json")["views"][view][engine]["frames"][str(seed)]
        require(pin["rgb16"] == digest and pin["job"] == key(job))
    frame = dict(job=key(job), rgb16=digest, capture=key(observed))
    usage = read(folder / "usage.json")
    require(usage["job"] == key(job) and usage["engine"] == engine)
    return pixels.astype(float), frame, usage


def summarize(seconds):
    values = np.array(seconds, dtype=float)
    require(values.shape == (3,) and np.isfinite(values).all() and values.min() > 0)
    p50, p95 = np.percentile(values, [50, 95])
    return dict(p50=float(p50), p95=float(p95))


def save_json(path, data):
    path.write_text(json.dumps(data, sort_keys=True, indent=2, allow_nan=False) + "\n")


def generate(first, root, out):
    out.mkdir(mode=0o700)
    reference = plates()
    oidn = base.digest(Path(os.environ["OIDN_LIB"]).read_bytes())
    require(oidn == read(base.HERE / "evidence.json")["oidn"])
    report = dict(
        delivery="BLOCKED",
        approval="PENDING",
        oidn=oidn,
        split=dict(single=ALL[0], pooled=list(ALL[:2]), reference=ALL[2]),
        order={str(s): schedule(s) for s in SEEDS},
        views={},
    )
    timings = {}
    candidates = []
    targets = []
    for seed in SEEDS:
        require(
            read(root / str(seed) / "jobs.json")
            == {v: key(job_for(v, seed)) for v in PAIRED}
        )
    for view in PAIRED:
        results = report["views"][view] = {}
        row = []
        held = []
        for engine in ENGINES:
            frames = {}
            usage = {}
            pixels = []
            for s in ALL:
                folder = (first if s == 710 else root / str(s)) / view / engine
                data, frames[str(s)], usage[str(s)] = collect(folder, view, engine, s)
                pixels.append(data)
            require(len({f["rgb16"] for f in frames.values()}) == 3)
            raw = base.display(pixels[0])
            require(np.array_equal(raw, tile(reference["raw"], view, engine)))
            single = tile(reference["filtered"], view, engine)
            start = time.monotonic()
            pooled = base.display(base.denoise((pixels[0] + pixels[1]) / 2))
            elapsed = time.monotonic() - start
            target = base.display(pixels[2])
            results[engine] = dict(
                frames=frames, scores=scores(raw, single, pooled, target)
            )
            timings[view + "-" + engine] = dict(
                batches=usage,
                filter_seconds=elapsed,
                seconds=summarize([u["seconds"] for u in usage.values()]),
            )
            row.append(pooled)
            held.append(target)
        candidates.append(np.hstack(row))
        targets.append(np.hstack(held))
        print(view, flush=True)
    report["pooled"] = base.save(out / "pooled.png", np.vstack(candidates))
    report["reference"] = base.save(out / "reference.png", np.vstack(targets))
    save_json(out / "evidence.json", report)
    save_json(out / "usage.json", timings)


if __name__ == "__main__":
    generate(*map(Path, sys.argv[1:]))
