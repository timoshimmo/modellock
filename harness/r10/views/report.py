"""Capture and compare quick previews without granting delivery."""

import json
import os
import sys
from hashlib import sha256
from pathlib import Path
import numpy as np
from PIL import Image, PngImagePlugin
from harness.r7.render import trial
from harness.r10.views.scenes import ENGINES, VIEWS, key, scene
from harness.r10.views.run import schedule, adapter
from harness.r10.views.denoise import denoise

HERE = Path(__file__).resolve().parent


def require(ok):
    if not ok:
        raise ValueError("incomplete or changed preview")


def read(path):
    return json.loads(path.read_bytes())


def digest(data):
    return sha256(data).hexdigest()


def capture(job, engine, record):
    # Only B changes the camera translation. Verify it before using R7's
    # axis-aligned orientation, projection and evaluated mesh checks.
    world = record["world"]
    require(key([row[3] for row in world]) == key([*map(trial.f, job["eye"]), 1.0]))
    canonical = [r[:] for r in world]
    for i, x in enumerate([3.0, trial.f(0.65), 1.5]):
        canonical[i][3] = x
    result = trial.check(job, engine, dict(record, world=canonical))
    expected = {
        name: dict(obj, uv=[list(map(float, p)) for p in obj["uv"]])
        for name, obj in job["objects"].items()
    }
    require(key(record["objects"]) == key(expected))
    return dict(result, world=world)


def display(rgb):
    require(
        rgb.shape == (360, 640, 3)
        and np.isfinite(rgb).all()
        and rgb.min() >= 0
        and rgb.any()
    )
    x = 128 * rgb.astype(float)
    linear = x / (1 + x)
    return np.rint(
        255
        * np.where(
            linear <= 0.0031308, 12.92 * linear, 1.055 * linear ** (1 / 2.4) - 0.055
        )
    ).astype("uint8")


def save(path, values):
    metadata = PngImagePlugin.PngInfo()
    metadata.add(b"sRGB", b"\x00")
    Image.fromarray(values).save(path, pnginfo=metadata)
    with Image.open(path) as im:
        require(
            im.info["srgb"] == 0
            and im.mode == "RGB"
            and np.array_equal(values, np.array(im))
        )
    return digest(path.read_bytes())


def metrics(pixels):
    return dict(
        median=float(np.median(pixels)),
        saturated=int((pixels == 255).any(axis=2).sum()),
        black=int((pixels == 0).all(axis=2).sum()),
    )


def compare(a, b):
    diff = np.abs(a.astype(float) - b)
    return dict(mae=float(diff.mean()), p95=float(np.percentile(diff, 95)))


def verify_frame(view, engine, job_hash, rgb_hash):
    pinned = read(HERE / "evidence.json")["views"][view][engine]
    require((job_hash, rgb_hash) == (pinned["job"], pinned["rgb16"]))


def render(folder, view, engine):
    import OpenEXR

    job = scene(view)
    require(key(read(folder / "job.json")) == key(job))
    require((folder / "worker.py").read_text() == adapter(engine))
    usage = read(folder / "usage.json")
    require(
        usage["engine"] == engine
        and usage["job"] == key(job)
        and 0 < usage["seconds"] < 540
        and usage["peak_rss_kib"] > 0
    )
    observed = capture(job, engine, read(folder / "capture.json"))
    pixels = OpenEXR.File(str(folder / "710.exr")).channels()["RGB"].pixels
    require(pixels.dtype == np.float16)
    rgb_hash = digest(pixels.astype("<f2").tobytes())
    verify_frame(view, engine, key(job), rgb_hash)
    raw = display(pixels)
    filtered = display(denoise(pixels))
    row = dict(
        job=key(job),
        worker=digest(adapter(engine).encode()),
        capture=observed,
        rgb16=rgb_hash,
        raw=metrics(raw),
        filtered=metrics(filtered),
        change=compare(raw, filtered),
    )
    return row, usage, raw, filtered


def generate(root, out):
    out.mkdir(mode=0o700)
    require(read(root / "manifest.json") == {v: key(scene(v)) for v in VIEWS})
    oidn = digest(Path(os.environ["OIDN_LIB"]).read_bytes())
    require(oidn == read(HERE.parents[1] / "r8/quality/evidence.json")["oidn_sha256"])
    report = dict(
        approval="PENDING",
        delivery="BLOCKED",
        oidn=oidn,
        order=list(schedule()),
        views={},
        plates={},
    )
    usage = {}
    images = {}
    for v, e in schedule():
        row, usage[v + "-" + e], raw, filtered = render(root / v / e, v, e)
        report["views"].setdefault(v, {})[e] = row
        images[v, e] = (raw, filtered)
    for idx, name in enumerate(["raw", "filtered"]):
        rows = []
        for view in VIEWS:
            left, right = [images[view, e][idx] for e in ENGINES]
            report["views"][view][name + "_gap"] = compare(left, right)
            if view != "omitted":
                rows.append(np.hstack([left, right]))
        report["plates"][name] = save(out / (name + ".png"), np.vstack(rows))
    report["caster"] = {}
    rows = []
    for e in ENGINES:
        a, b = [images[v, e][0] for v in ("FX03", "omitted")]
        report["caster"][e] = compare(a, b)
        rows.append(np.hstack([a, b]))
    report["plates"]["caster"] = save(out / "caster.png", np.vstack(rows))
    for name, obj in (("evidence", report), ("usage", usage)):
        (out / (name + ".json")).write_text(
            json.dumps(obj, sort_keys=True, allow_nan=False, indent=2) + "\n"
        )


if __name__ == "__main__":
    generate(*map(Path, sys.argv[1:]))
