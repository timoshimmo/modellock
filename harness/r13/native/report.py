"""Assemble the fixed film without blending. All comparisons use the R12 transform."""

from pathlib import Path
import json
import os
import sys
import time
import numpy as np
import OpenEXR
from PIL import Image
from harness.r12.full import report as full
from harness.r12.colour.exr import write
from harness.r13.controls.run import OFFSETS
from harness.r13.native.run import (
    probe_job,
    COUNT,
    ENGINE,
    WIDTH,
    HEIGHT,
    tile,
    receipt,
    base,
    key,
    require,
)

HERE = Path(__file__).resolve().parent


def digest(a):
    return base.digest(a.astype("<f2", copy=False).tobytes())


def jobs():
    return [key(tile(i)) for i in range(COUNT)]


def composite():
    return key(
        dict(engine=ENGINE, ordered_jobs=jobs(), assembly="direct RGB16 row-major")
    )


def read_tile(image, w=WIDTH, h=HEIGHT):
    require(len(image.parts) == 1 and set(image.channels()) == {"RGB"})
    header = image.header()
    for field in ("dataWindow", "displayWindow"):
        require(np.array_equal(header[field], [[0, 0], [w - 1, h - 1]]))
    a = image.channels()["RGB"].pixels
    full.validate(a, (h, w, 3))
    require(a.dtype == np.float16)
    return a


def stitch(parts):
    canvas = np.empty(full.SHAPE, dtype=np.float16)
    mask = np.zeros(full.SHAPE[:2], dtype=bool)
    for i, a in parts:
        x, y, w, h = tile(i)["region"]
        region = np.s_[y : y + h, x : x + w]
        require(a.shape == (h, w, 3) and not mask[region].any())
        canvas[region] = a
        mask[region] = True
    require(mask.all())
    return canvas


def load(root):
    require(base.read(root / "manifest.json") == jobs())
    parts = []
    rows = []
    usage = []
    pinned = HERE / "evidence.json"
    for i in range(COUNT):
        folder = root / str(i)
        hashes = receipt(folder, i)
        require(hashes == base.read(folder / "receipt.json"))
        u = base.read(folder / "usage.json")
        require(
            u["job"] == key(tile(i))
            and 0 < u["seconds"] < 540
            and u["peak_rss_kib"] > 0
        )
        usage.append(dict(u, receipt=hashes))
        a = read_tile(OpenEXR.File(str(folder / f"{1300 + i}.exr")))
        parts.append((i, a))
        rows.append(
            dict(
                job=u["job"],
                region=tile(i)["region"],
                seed=1300 + i,
                rgb16=digest(a),
                capture=hashes["capture.json"],
            )
        )
    require(len({row["rgb16"] for row in rows}) == COUNT)
    if pinned.exists():
        require(
            [r["rgb16"] for r in rows]
            == [r["rgb16"] for r in base.read(pinned)["tiles"]]
        )
    return stitch(parts), rows, usage


def residual_steps(candidate, ref):
    # The independent single-region render crosses both joins at local (90,90).
    err = candidate.astype(float) - ref
    result = {}
    for axis, name in enumerate(("horizontal", "vertical")):
        delta = np.abs(np.diff(err, axis=axis))
        result[name] = [float(delta.take(i, axis=axis).mean()) for i in (88, 89, 90)]
    return result


def field_steps(candidate, ref):
    """Probe all full-width/height joins against a monolithic lower-sample film."""
    full.validate(candidate)
    full.validate(ref)
    err = candidate.astype(float) - ref
    result = {}
    for axis, stride, label in ((0, HEIGHT, "y"), (1, WIDTH, "x")):
        delta = np.abs(np.diff(err, axis=axis))
        for k in range(stride, err.shape[axis], stride):
            result[f"{label}{k}"] = [
                float(delta.take(j, axis=axis).mean()) for j in (k - 2, k - 1, k)
            ]
    return result


def probes(root, out):
    records = {}
    for i, (x, y) in enumerate(OFFSETS):
        name = f"{x}-{y}"
        folder = root / str(i)
        hashes = receipt(folder, i, True)
        require(hashes == base.read(folder / "receipt.json"))
        data = read_tile(OpenEXR.File(str(folder / "914.exr")), 120, 90)
        records[name] = dict(
            job=key(probe_job(i)), rgb16=digest(data), capture=hashes["capture.json"]
        )
        (out / (name + ".rgb16")).write_bytes(data.astype("<f2").tobytes())
    if (HERE / "evidence.json").exists():
        require(records == base.read(HERE / "evidence.json")["probes"])
    return records


def controls(folder=HERE, records=None):
    if records is None:
        records = base.read(folder / "evidence.json")["probes"]
    repeat = full.HERE.parent / "region/repeat"
    pin = base.read(repeat / "evidence.json")["engines"][ENGINE]["rgb16"]
    yield ENGINE, full.ROI, reference(repeat / "mitsuba.rgb16", pin, 135, 180)
    parent = HERE.parent / "controls"
    pins = base.read(parent / "evidence.json")["regions"]
    for x, y in OFFSETS:
        name = f"{x}-{y}"
        yield (
            name,
            np.s_[y : y + 90, x : x + 120],
            reference(folder / (name + ".rgb16"), records[name]["rgb16"], 90, 120),
        )
        yield (
            "cycles-" + name,
            np.s_[y : y + 90, x : x + 120],
            reference(parent / (name + ".rgb16"), pins[name]["rgb16"], 90, 120),
        )


def reference(path, pin, h, w):
    data = path.read_bytes()
    require(base.digest(data) == pin)
    pixels = np.frombuffer(data, dtype="<f2").reshape(h, w, 3)
    full.validate(pixels, (h, w, 3))
    return full.encode(pixels)


def assess(rgb, filtered, out, records):
    prior = base.read(full.HERE / "evidence.json")["engines"][ENGINE]
    exr = full.HERE / "mitsuba.exr"
    png = full.HERE / "mitsuba.png"
    require(
        base.digest(exr.read_bytes()) == prior["format"]["exr_sha256"]
        and base.digest(png.read_bytes()) == prior["display"]
    )
    old = OpenEXR.File(str(exr)).channels()["RGB"].pixels
    frames = dict(
        raw8=full.encode(old),
        filtered8=np.array(Image.open(png)),
        raw128=full.encode(rgb),
        filtered128=full.encode(filtered),
    )
    measures = {}
    details = []
    for name, roi, target in controls(out, records):
        values = {k: a[roi] for k, a in frames.items()}
        measures[name] = {k: base.compare(v, target) for k, v in values.items()}
        if name.startswith("cycles-"):
            continue
        strip = np.hstack([*values.values(), target])
        if name == ENGINE:
            steps = {k: residual_steps(v, target) for k, v in values.items()}
        details.append(
            np.array(
                Image.fromarray(strip).resize((1200, 180), Image.Resampling.NEAREST)
            )
        )
    return dict(
        scores=measures,
        steps=steps,
        joins={
            k: field_steps(frames[k + "128"], frames[k + "8"])
            for k in ("raw", "filtered")
        },
        detail=base.save(out / "detail.png", np.vstack(details)),
        raw=base.save(out / "raw.png", frames["raw128"]),
        filtered=base.save(out / "filtered.png", frames["filtered128"]),
        comparison=base.save(
            out / "comparison.png",
            np.hstack(
                [full.encode(full.reduce_linear(v)) for v in (old, rgb, filtered)]
            ),
        ),
    )


def generate(root, probe_root, out):
    out.mkdir(mode=0o700)
    pixels, rows, usage = load(root)
    fmt = write(out / "mitsuba.exr", pixels, composite(), ENGINE, 128)
    oidn = base.digest(Path(os.environ["OIDN_LIB"]).read_bytes())
    require(oidn == base.read(base.HERE / "evidence.json")["oidn"])
    start = time.monotonic()
    filtered = full.denoise(pixels)
    elapsed = time.monotonic() - start
    full.validate(filtered)
    records = probes(probe_root, out)
    report = dict(
        probes=records,
        delivery="BLOCKED",
        approval="PENDING",
        tiles=rows,
        format=fmt,
        oidn=oidn,
        **assess(pixels, filtered, out, records),
    )
    timings = dict(
        tiles=usage,
        wall_seconds=base.read(root / "elapsed.json"),
        filter_seconds=elapsed,
        sum_seconds=sum(u["seconds"] for u in usage),
        max_worker_kib=max(u["peak_rss_kib"] for u in usage),
    )
    for name, data in (("usage", timings), ("evidence", report)):
        (out / (name + ".json")).write_text(
            json.dumps(data, allow_nan=False, sort_keys=True, indent=2) + "\n"
        )


if __name__ == "__main__":
    generate(*map(Path, sys.argv[1:]))
