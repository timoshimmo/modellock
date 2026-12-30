"""Compare a full-raster diagnostic, a native crop and held-out preview."""

from pathlib import Path
import json
import os
import sys
import time
import numpy as np
from PIL import Image
from harness.r11.preview import report as previous
from harness.r12.full.run import job, inspect, ENGINES, require, base, key
from harness.r12.full.denoise import denoise
from harness.r12.region import report as crop

HERE = Path(__file__).resolve().parent
SHAPE = (1080, 1920, 3)
ROI = (slice(270, 405), slice(870, 1050))


def validate(a, shape=SHAPE):
    require(a.shape == shape and np.isfinite(a).all() and a.min() >= 0 and a.any())


def encode(a):
    x = a.astype(float) * 128
    linear = x / (1 + x)
    return np.rint(
        255
        * np.where(
            linear <= 0.0031308, 12.92 * linear, 1.055 * linear ** (1 / 2.4) - 0.055
        )
    ).astype("uint8")


def reduce_linear(a):
    validate(a)
    return a.reshape(360, 3, 640, 3, 3).mean(axis=(1, 3), dtype=np.float64)


def reference(engine):
    path = previous.HERE / "reference.png"
    require(
        base.digest(path.read_bytes())
        == base.read(previous.HERE / "evidence.json")["reference"]
    )
    held = previous.tile(np.array(Image.open(path)), "FX04A", engine)
    prior = {n: previous.tile(p, "FX04A", engine) for n, p in previous.plates().items()}
    return held, prior


def load(folder, engine):
    import OpenEXR

    require(inspect(folder, engine) == base.read(folder / "receipt.json"))
    data = OpenEXR.File(str(folder / "812.exr")).channels()["RGB"].pixels
    validate(data)
    require(data.dtype == np.float16)
    if (HERE / "evidence.json").exists():
        pinned = base.read(HERE / "evidence.json")["engines"][engine]["format"]
        require(base.digest(data.astype("<f2").tobytes()) == pinned["rgb16"])
    return data


def region(root, engine):
    import OpenEXR

    folder = root / engine
    crop_job = dict(job(), region=[870, 270, 180, 135], samples=128)
    require(key(base.read(folder / "job.json")) == key(crop_job))
    record = crop.verify(engine, crop_job, base.read(folder / "capture.json"))
    require(
        key(record)
        == key(
            base.read(base.HERE / "evidence.json")["views"]["FX04A"][engine]["capture"]
        )
    )
    data = OpenEXR.File(str(folder / "812.exr")).channels()["RGB"].pixels
    validate(data, (135, 180, 3))
    check_region(engine, data)
    return data


def check_region(engine, data):
    require(data.dtype == np.float16)
    pinned = base.read(crop.HERE / "evidence.json")["engines"][engine]
    require(base.digest(data.astype("<f2").tobytes()) == pinned["rgb16"])


def assess(pixels, candidate, target, engine):
    validate(pixels)
    validate(candidate)
    validate(target, (135, 180, 3))
    held, prior = reference(engine)
    reduced = base.display(reduce_linear(pixels))
    filtered = base.display(reduce_linear(candidate))
    ref = encode(target)
    crops = [encode(pixels[ROI]), encode(candidate[ROI]), ref]
    measures = dict(
        reduced={
            n: base.compare(v, held)
            for n, v in dict(
                preview_raw=prior["raw"],
                preview_filtered=prior["filtered"],
                native_raw=reduced,
                native_filtered=filtered,
            ).items()
        },
        crop={
            n: base.compare(v, ref)
            for n, v in zip(("raw", "filtered"), crops[:2], strict=True)
        },
        region_rgb16=base.digest(target.astype("<f2").tobytes()),
    )
    return measures, np.hstack(crops), np.hstack([prior["filtered"], filtered])


def generate(raw, crops, out):
    from harness.r12.colour.exr import write

    out.mkdir(mode=0o700)
    oidn = base.digest(Path(os.environ["OIDN_LIB"]).read_bytes())
    require(oidn == base.read(base.HERE / "evidence.json")["oidn"])
    report = dict(delivery="BLOCKED", approval="PENDING", oidn=oidn, engines={})
    usage = {}
    details = []
    plates = []
    for engine in ENGINES:
        folder = raw / engine
        pixels = load(folder, engine)
        target = region(crops, engine)
        fmt = write(out / (engine + ".exr"), pixels, key(job()), engine, 8)
        start = time.monotonic()
        candidate = denoise(pixels)
        usage[engine] = dict(
            filter_seconds=time.monotonic() - start,
            render=base.read(folder / "usage.json"),
        )
        measures, detail, plate = assess(pixels, candidate, target, engine)
        row = dict(
            format=fmt,
            measures=measures,
            display=base.save(out / (engine + ".png"), encode(candidate)),
        )
        report["engines"][engine] = row
        details.append(detail)
        plates.append(plate)
    report["detail"] = base.save(out / "detail.png", np.vstack(details))
    report["comparison"] = base.save(out / "comparison.png", np.vstack(plates))
    for name, data in (("usage", usage), ("evidence", report)):
        (out / (name + ".json")).write_text(
            json.dumps(data, allow_nan=False, sort_keys=True, indent=2) + "\n"
        )


if __name__ == "__main__":
    generate(*map(Path, sys.argv[1:]))
