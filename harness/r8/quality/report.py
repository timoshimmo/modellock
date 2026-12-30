"""Compare equal-seed CPU profiles. Raw metrics precede optional display processing."""

from hashlib import sha256
import json
import os
from pathlib import Path
import sys

import numpy as np
from PIL import Image
from harness.r7.assurance.bind import bind, inputs
from harness.r7.render import trial
from harness.r8.regions.project import labels
from harness.r8.quality.denoise import denoise

HERE = Path(__file__).resolve().parent
ENGINES = ("cycles", "mitsuba")


def require(ok):
    if not ok:
        raise ValueError("incomplete quality observation")


def digest(raw):
    return sha256(raw).hexdigest()


def display(rgb, legacy=False):
    require(rgb.shape == (192, 288, 3) and np.isfinite(rgb).all() and rgb.min() >= 0)
    if legacy:
        linear = np.clip(rgb * 32, 0, 1)
    else:
        exposed = rgb * 128
        linear = exposed / (1 + exposed)
    srgb = np.where(
        linear <= 0.0031308, 12.92 * linear, 1.055 * linear ** (1 / 2.4) - 0.055
    )
    return np.round(srgb * 255).astype("uint8")


def metrics(image, mask):
    y = image.astype(float) @ np.array([0.2126, 0.7152, 0.0722])
    require(mask.shape == y.shape and mask.dtype == bool and mask.any())
    p10, p50, p90 = np.percentile(y[mask], [10, 50, 90])
    return dict(
        bench_median_code=float(p50),
        bench_p90_minus_p10=float(p90 - p10),
        saturated_pixels=int((image == 255).any(axis=2).sum()),
    )


def sample_delta(a, b):
    require(
        a.shape == b.shape == (192, 288, 3)
        and np.isfinite(a).all()
        and np.isfinite(b).all()
    )
    diff = np.abs(a - b)
    return dict(mae=float(diff.mean()), p95=float(np.percentile(diff, 95)))


def profile(folder, engine, spp, mask):
    import OpenEXR

    job = bind(*inputs())
    job["samples"] = spp
    require(
        trial.digest(json.loads((folder / "job.json").read_bytes()))
        == trial.digest(job)
    )
    capture = trial.check(
        job, engine, json.loads((folder / "capture.json").read_bytes())
    )
    frames = []
    for seed in job["seeds"]:
        pixels = OpenEXR.File(str(folder / f"{seed}.exr")).channels()["RGB"].pixels
        require(
            pixels.shape == (192, 288, 3)
            and pixels.dtype == np.float16
            and np.isfinite(pixels).all()
            and pixels.min() >= 0
            and pixels.any()
        )
        frames.append(pixels.astype(float))
    hashes = [digest(a.astype("<f2").tobytes()) for a in frames]
    require(len(set(hashes)) == 2)
    mean = np.mean(frames, axis=0)
    filtered = denoise(mean)
    legacy = display(mean, True)
    mapped = display(mean)
    output = display(filtered)
    data = dict(
        job=trial.digest(job),
        capture=capture,
        rgb16=hashes,
        raw_seed_delta=sample_delta(*frames),
        filter_change=sample_delta(mean, filtered),
        legacy=metrics(legacy, mask),
        mapped=metrics(mapped, mask),
        filtered=metrics(output, mask),
    )
    return data, legacy, mapped, output


def save(path, image):
    Image.fromarray(image).save(path)
    return digest(path.read_bytes())


def validate_usage(record, engine, spp):
    require(record["engine"] == engine and record["spp"] == spp)
    for key in ("seconds", "peak_rss_kib"):
        value = record[key]
        require(type(value) in (int, float) and np.isfinite(value) and value > 0)


def generate(root, out):
    out.mkdir(mode=0o700)
    lab = labels()
    mask = np.char.startswith(lab.astype(str), "unit")
    require(mask.sum() == 5464)
    prior = json.loads((trial.HERE / "evidence.json").read_bytes())
    rows = {}
    images = {}
    costs = {}
    for engine in ENGINES:
        for spp in (24, 192):
            path = root / str(spp) / engine
            tag = f"{engine}-{spp}"
            row, legacy, mapped, filtered = profile(path, engine, spp, mask)
            require(row["capture"]["objects"] == prior["engines"][engine]["objects"])
            if spp == 24:
                require(row["rgb16"] == prior["engines"][engine]["rgb16"])
            else:
                require(set(row["rgb16"]).isdisjoint(prior["engines"][engine]["rgb16"]))
            images[tag] = (legacy, mapped, filtered)
            row["png"] = save(out / (tag + ".png"), filtered)
            rows[tag] = row
            costs[tag] = json.loads((path / "usage.json").read_bytes())
            validate_usage(costs[tag], engine, spp)

    def pair(spp, idx):
        return np.hstack([images[f"{e}-{spp}"][idx] for e in ENGINES])

    original = pair(24, 0)
    require(np.array_equal(original, np.array(Image.open(trial.HERE / "pair.png"))))
    proof = np.vstack([original, pair(192, 0), pair(192, 1), pair(192, 2)])
    report = dict(
        delivery="BLOCKED",
        approval="PENDING",
        profiles=rows,
        bench_pixels=int(mask.sum()),
        plate=save(out / "comparison.png", proof),
        oidn_sha256=digest(Path(os.environ["OIDN_LIB"]).read_bytes()),
    )
    for name, record in (("evidence", report), ("usage", costs)):
        (out / (name + ".json")).write_text(
            json.dumps(record, sort_keys=True, indent=2, allow_nan=False) + "\n"
        )


if __name__ == "__main__":
    generate(Path(sys.argv[1]), Path(sys.argv[2]))
