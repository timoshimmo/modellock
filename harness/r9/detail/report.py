"""Measure display error against held-out noisy references, never release eligibility."""

import json
import os
from pathlib import Path
import sys
import numpy as np
from PIL import Image
from harness.r8.quality import report as base
from harness.r9.detail.run import reference, trial
from harness.r9.detail.filter import guided
from harness.r9.detail.guides import guides

HERE = Path(__file__).resolve().parent
SHAPE = (192, 288, 3)


def require(ok):
    if not ok:
        raise ValueError("incomplete or mismatched FX02 evaluation")


def read(path):
    return json.loads(path.read_bytes())


def validate(frame):
    require(
        frame.shape == SHAPE
        and frame.dtype == np.dtype("<f2")
        and np.isfinite(frame).all()
        and frame.min() >= 0
        and frame.any()
    )
    return frame.astype(float)


def extract(raw, out, engine, repeat=False):
    import OpenEXR

    folder = raw / engine
    job = reference(repeat)
    require(trial.digest(read(folder / "job.json")) == trial.digest(job))
    capture = trial.check(job, engine, read(folder / "capture.json"))
    usage = read(folder / "usage.json")
    base.validate_usage(usage, engine, job["samples"])
    require(usage["job"] == trial.digest(job))
    for seed in job["seeds"]:
        pixels = OpenEXR.File(str(folder / f"{seed}.exr")).channels()["RGB"].pixels
        validate(pixels)
        pixels.tofile(out / f"{engine}-{seed}.rgb16")
    (out / f"{engine}.json").write_text(
        json.dumps(dict(usage=usage, capture=capture), sort_keys=True, indent=2) + "\n"
    )


def load(folder, tag, seed):
    raw = (folder / f"{tag}-{seed}.rgb16").read_bytes()
    return validate(np.frombuffer(raw, dtype="<f2").reshape(SHAPE)), base.digest(raw)


def errors(candidate, target, mask):
    require(
        candidate.shape == target.shape == SHAPE
        and candidate.dtype == target.dtype == np.uint8
    )
    require(mask.shape == SHAPE[:2] and mask.dtype == bool and mask.any())
    delta = candidate.astype(float) - target
    return dict(
        mae=float(abs(delta).mean()),
        boundary_mae=float(abs(delta[mask]).mean()),
        rmse=float(np.sqrt((delta**2).mean())),
    )


def ensemble(mean, denoise=base.denoise):
    # Apply and undo each orientation before combining in scene-linear light.
    predictions = []
    for axes in [(), (0,), (1,), (0, 1)]:
        prediction = denoise(np.flip(mean, axis=axes))
        predictions.append(np.flip(prediction, axis=axes))
    return np.mean(predictions, axis=0)


def evaluate(folder, out, filtering, repeat=False):
    prior = read(base.HERE / "evidence.json")
    albedo, normal, edge = guides()
    report = dict(
        delivery="BLOCKED",
        approval="PENDING",
        edge_pixels=int(edge.sum()),
        guides=[base.digest(a.astype("<f4").tobytes()) for a in (albedo, normal)],
        engines={},
    )
    columns = []
    job = reference(repeat)
    if filtering:
        require(
            base.digest(Path(os.environ["OIDN_LIB"]).read_bytes())
            == prior["oidn_sha256"]
        )
    for engine in base.ENGINES:
        tag = engine + "-192"
        original = prior["profiles"][tag]
        record = read(folder / f"{engine}.json")
        require(record["capture"] == original["capture"])
        base.validate_usage(record["usage"], engine, job["samples"])
        require(record["usage"]["job"] == trial.digest(job))
        inputs, hashes = zip(*(load(base.HERE, tag, seed) for seed in (101, 202)))
        require(list(hashes) == original["rgb16"])
        frames, digests = zip(*(load(folder, engine, seed) for seed in job["seeds"]))
        require(len(set(hashes + digests)) == 4)
        if repeat:
            initial = read(out.parent / "evidence.json")["engines"][engine]
            require(set(digests).isdisjoint(initial["rgb16"]))
        mean = np.mean(inputs, axis=0)
        target = base.display(np.mean(frames, axis=0))
        baseline = base.HERE / (tag + ".png")
        require(base.digest(baseline.read_bytes()) == original["png"])
        legacy = np.array(Image.open(baseline))
        if filtering:
            averaged = base.display(ensemble(mean))
            candidate = base.display(guided(mean, albedo, normal))
        else:
            source = out.parent if repeat else folder
            averaged = np.array(Image.open(source / f"{engine}-ensemble.png"))
            candidate = np.array(Image.open(source / f"{engine}.png"))
        stats = dict(
            rgb16=digests,
            ensemble_png=initial["ensemble_png"]
            if repeat
            else base.save(out / f"{engine}-ensemble.png", averaged),
            png=initial["png"]
            if repeat
            else base.save(out / f"{engine}.png", candidate),
            reference_delta=base.sample_delta(*frames),
        )
        for name, image in (
            ("raw", base.display(mean)),
            ("r8", legacy),
            ("guided", candidate),
            ("ensemble", averaged),
        ):
            stats[name] = dict(
                pair=errors(image, target, edge),
                individual=[errors(image, base.display(f), edge) for f in frames],
            )
        report["engines"][engine] = stats
        columns.append(np.vstack([legacy, candidate, averaged, target]))
    report["plate"] = base.save(out / "comparison.png", np.hstack(columns))
    (out / "evidence.json").write_text(
        json.dumps(report, sort_keys=True, indent=2, allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    out = Path(sys.argv[1])
    out.mkdir(mode=0o700)
    if len(sys.argv) not in (2, 4):
        raise SystemExit("report OUTPUT [INITIAL_RAW REPEAT_RAW]")
    for repeat in (False, True):
        dest = out / "repeat" if repeat else out
        if repeat:
            dest.mkdir(mode=0o700)
        if len(sys.argv) == 4:
            for engine in base.ENGINES:
                extract(Path(sys.argv[2 + int(repeat)]), dest, engine, repeat)
            folder = dest
        else:
            folder = HERE / "repeat" if repeat else HERE
        evaluate(
            folder,
            dest,
            not repeat and (len(sys.argv) == 4 or bool(os.environ.get("OIDN_LIB"))),
            repeat,
        )
