"""Bind native crop readback to FX04A, keeping appearance separate."""

import json
from pathlib import Path
import sys

import numpy as np
from PIL import Image

from harness.r12.full import report as full

from harness.r12.region.report import base, require, key
from harness.r13.controls.run import OFFSETS, request, trial, worker

HERE = Path(__file__).resolve().parent


def settings(x, y):
    bounds = (x / 1920, (1080 - y - 90) / 1080, (x + 120) / 1920, (1080 - y) / 1080)
    return dict(
        full=[1920, 1080],
        scale=100,
        active=True,
        crop=True,
        bounds=list(map(trial.f, bounds)),
        samples=128,
        aspect=[1.0, 1.0],
    )


def verify(x, y, job, record):
    require(key(job) == key(request(x, y)))
    require(key(record["region"]) == key(settings(x, y)))
    observed = base.capture(job, "cycles", record)
    prior = base.read(base.HERE / "evidence.json")["views"]["FX04A"]["cycles"]
    require(key(observed) == key(prior["capture"]))
    return observed


def raw_pixels(pixels):
    require(
        pixels.shape == (90, 120, 3)
        and pixels.dtype == np.float16
        and np.isfinite(pixels).all()
        and pixels.min() >= 0
        and pixels.any()
    )
    return pixels.astype("<f2").tobytes()


def baselines():
    import OpenEXR

    pinned = base.read(full.HERE / "evidence.json")["engines"]["cycles"]
    path = full.HERE / "cycles.exr"
    png = full.HERE / "cycles.png"
    require(base.digest(path.read_bytes()) == pinned["format"]["exr_sha256"])
    require(base.digest(png.read_bytes()) == pinned["display"])
    raw = OpenEXR.File(str(path)).channels()["RGB"].pixels
    with Image.open(png) as image:
        return raw, np.array(image)


def generate(root, out):
    import OpenEXR

    out.mkdir(mode=0o700)
    prior, filtered = baselines()
    code = worker("cycles")
    data = dict(
        delivery="BLOCKED",
        profile="PREVIEW_REGION",
        seed=913,
        worker=base.digest(code.encode()),
        regions={},
    )
    for x, y in OFFSETS:
        name = f"{x}-{y}"
        path = root / name
        require((path / "worker.py").read_text() == code)
        job = base.read(path / "job.json")
        record = base.read(path / "capture.json")
        capture = verify(x, y, job, record)
        image = OpenEXR.File(str(path / "913.exr"))
        windows = {
            k: np.asarray(image.header()[k]).tolist()
            for k in ("dataWindow", "displayWindow")
        }
        require(all(box == [[0, 0], [119, 89]] for box in windows.values()))
        pixels = image.channels()["RGB"].pixels
        raw = raw_pixels(pixels)
        reference = full.encode(pixels)
        roi = (slice(y, y + 90), slice(x, x + 120))
        scores = dict(
            raw=base.compare(full.encode(prior[roi]), reference),
            filtered=base.compare(filtered[roi], reference),
        )
        (out / f"{name}.rgb16").write_bytes(raw)
        data["regions"][name] = dict(
            job=key(job),
            bounds=job["region"],
            settings=record["region"],
            capture=capture,
            windows=windows,
            rgb16=base.digest(raw),
            scores=scores,
        )
    (out / "evidence.json").write_text(
        json.dumps(data, allow_nan=False, sort_keys=True, indent=2) + "\n"
    )


if __name__ == "__main__":
    generate(*map(Path, sys.argv[1:]))
