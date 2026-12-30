"""Keep a preview-only renderer region separate from full-frame evidence."""

import json
from pathlib import Path
import sys
import numpy as np
from harness.r10.views import report as base
from harness.r12.region.run import ENGINES, job, key, worker

HERE = Path(__file__).resolve().parent


def require(value):
    if not value:
        raise ValueError("unresolved region")


def expected(engine):
    return {
        "cycles": dict(
            full=[1920, 1080],
            scale=100,
            active=True,
            crop=True,
            bounds=[870 / 1920, 675 / 1080, 1050 / 1920, 810 / 1080],
            samples=128,
            aspect=[1.0, 1.0],
        ),
        "mitsuba": dict(
            full=[1920, 1080], offset=[870, 270], crop=[180, 135], samples=128
        ),
    }[engine]


def verify(engine, request, record):
    require(key(request) == key(job()))
    require(key(record["region"]) == key(expected(engine)))
    capture = base.capture(request, engine, record)
    prior = base.read(base.HERE / "evidence.json")["views"]["FX04A"][engine]
    require(key(capture) == key(prior["capture"]))
    return capture


def display(pixels):
    require(
        pixels.shape == (135, 180, 3)
        and pixels.dtype == np.float16
        and np.isfinite(pixels).all()
        and pixels.min() >= 0
        and pixels.any()
    )
    # R10 transform is calibrated for a fixed canvas. Padding is black and
    # cannot affect this strictly per-channel operation.
    padded = np.zeros((360, 640, 3), dtype=np.float16)
    padded[:135, :180] = pixels
    return base.display(padded)[:135, :180]


def generate(root, out):
    import OpenEXR

    out.mkdir(mode=0o700)
    report = dict(
        delivery="BLOCKED",
        profile="PREVIEW_REGION",
        job=key(job()),
        bounds=job()["region"],
        engines={},
    )
    images = []
    usage = {}
    for engine in ENGINES:
        folder = root / engine
        record = base.read(folder / "capture.json")
        capture = verify(engine, base.read(folder / "job.json"), record)
        require((folder / "worker.py").read_text() == worker(engine))
        u = base.read(folder / "usage.json")
        require(
            u["engine"] == engine
            and u["job"] == key(job())
            and 0 < u["seconds"] < 540
            and u["peak_rss_kib"] > 0
        )
        usage[engine] = u
        f = OpenEXR.File(str(folder / "812.exr"))
        pixels = f.channels()["RGB"].pixels
        images.append(display(pixels))
        raw = pixels.astype("<f2").tobytes()
        (out / (engine + ".rgb16")).write_bytes(raw)
        windows = {
            k: np.array(f.header()[k]).tolist() for k in ("displayWindow", "dataWindow")
        }
        require(all(box == [[0, 0], [179, 134]] for box in windows.values()))
        report["engines"][engine] = dict(
            rgb16=base.digest(raw),
            windows=windows,
            capture=capture,
            settings=record["region"],
            worker=base.digest(worker(engine).encode()),
        )
    report["plate"] = base.save(out / "pair.png", np.hstack(images))
    report["display_gap"] = base.compare(*images)
    for name, data in (("evidence", report), ("usage", usage)):
        (out / (name + ".json")).write_text(
            json.dumps(data, allow_nan=False, sort_keys=True, indent=2) + "\n"
        )


if __name__ == "__main__":
    generate(*map(Path, sys.argv[1:]))
