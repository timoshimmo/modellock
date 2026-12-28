"""Independent output checks, paired metrics and tagged sRGB review plates."""

import gzip
import json
from pathlib import Path
import sys
import statistics
import OpenEXR
import numpy as np
from PIL import Image, ImageCms
from fixtures import job, VIEWS
from run import hashfile, plan, HERE


def read(path, w, h):
    f = OpenEXR.File(str(path))
    pixels = f.channels()["RGB"].pixels
    if (
        pixels.shape != (h, w, 3)
        or pixels.dtype != np.float16
        or not np.isfinite(pixels).all()
    ):
        raise ValueError("EXR size, channel, precision or finite check")
    if f.header()["pixelAspectRatio"] != 1:
        raise ValueError("aspect")
    return pixels.astype("float32")


def display(im):
    x = np.clip(im, 0, 1)
    return np.where(x <= 0.0031308, x * 12.92, 1.055 * x ** (1 / 2.4) - 0.055)


def save(im, path):
    icc = ImageCms.ImageCmsProfile(ImageCms.createProfile("sRGB")).tobytes()
    Image.fromarray(np.rint(display(im) * 255).astype("uint8")).save(
        path, icc_profile=icc
    )
    with Image.open(path) as check:
        if check.info.get("icc_profile") != icc:
            raise ValueError("profile lost")


def plate(folder, out, profile="preview", seed=101):
    out.mkdir(exist_ok=True)
    for i, v in enumerate(VIEWS):
        paths = [
            folder / f"{v}-{profile}-{seed}-{e}" / "raw.exr"
            for e in ("cycles", "mitsuba")
        ]
        if not all(p.exists() and (p.parent / "result.json").exists() for p in paths):
            continue
        from fixtures import PROFILES

        images = [read(p, *PROFILES[profile][:2]) for p in paths]
        if i in (0, 2, 3):
            images.reverse()
        h, w, _ = images[0].shape
        save(
            np.concatenate([images[0], np.full((h, 6, 3), 0.04), images[1]], axis=1),
            out / (v + ".png"),
        )


def collect(folder, final=False):
    from verify_boxes import verify_job

    rows = [json.loads(s) for s in (folder / "runs.jsonl").read_text().splitlines()]
    if [(r["view"], r["profile"], r["seed"], r["engine"]) for r in rows] != list(
        plan(final)
    ):
        raise ValueError("incomplete or reordered run")
    for r in rows:
        d = folder / r["id"]
        if r["exit"] or any(
            hashfile(d / name) != r[key]
            for name, key in [
                ("job.json", "job"),
                ("raw.exr", "output"),
                ("result.json", "capture"),
            ]
        ):
            raise ValueError("missing or altered output")
        if hashfile(HERE / (r["engine"] + "_worker.py")) != r["adapter"]:
            raise ValueError("worker changed")
        if r["texture"] and hashfile(d / "texture.png") != r["texture"]:
            raise ValueError("asset changed")
        data = job(r["view"], r["profile"], r["seed"])
        if data != json.loads((d / "job.json").read_bytes()):
            raise ValueError("recipe changed")
        r["geometryAudit"] = verify_job(
            data, json.loads((d / "result.json").read_bytes()), r["engine"]
        )
        im = read(d / "raw.exr", data["width"], data["height"])
        r["luma"] = float((im @ [0.2126, 0.7152, 0.0722]).mean())
        r["channelClipFraction"] = float((im > 1).mean())
        r["gpu"] = None
        r["delivery"] = "BLOCKED"
    for a, b in zip(rows[::2], rows[1::2]):
        if (a["job"], a["texture"]) != (b["job"], b["texture"]):
            raise ValueError("unpaired")
    return rows


def metrics(folder, rows):
    result = []
    for v in VIEWS:
        for p in ("draft", "preview"):
            means = []
            for e in ["cycles", "mitsuba"]:
                cohort = [
                    r
                    for r in rows
                    if r["view"] == v
                    and r["profile"] == p
                    and r["engine"] == e
                    and r["seed"] != 1
                ]
                data = job(v, p, 0)
                images = np.stack(
                    [
                        read(
                            folder / r["id"] / "raw.exr", data["width"], data["height"]
                        )
                        for r in cohort
                    ]
                )
                means.append(images.mean(axis=0))
                result.append(
                    dict(
                        view=v,
                        profile=p,
                        engine=e,
                        n=len(cohort),
                        meanWall=statistics.mean(r["wall_s"] for r in cohort),
                        minWall=min(r["wall_s"] for r in cohort),
                        maxWall=max(r["wall_s"] for r in cohort),
                        meanPrep=statistics.mean(r["prep_s"] for r in cohort),
                        meanRenderWrite=statistics.mean(
                            r["render_s"] + r.get("write_s", 0) for r in cohort
                        ),
                        peakMiB=max(r["peak_kib"] for r in cohort) / 1024,
                        throughputPerHour=3600
                        * len(cohort)
                        / sum(r["wall_s"] for r in cohort),
                        noise=float(
                            np.sqrt(display(images).var(axis=0, ddof=1).mean())
                        ),
                    )
                )
            error = float(np.abs(display(means[0]) - display(means[1])).mean())
            for item in result[-2:]:
                item["pairedMAE"] = error
    return result


if __name__ == "__main__":
    folder, out = map(Path, sys.argv[1:3])
    out.mkdir(exist_ok=True)
    rows = collect(folder)
    captures = {r["id"]: (folder / r["id"] / "result.json").read_text() for r in rows}
    (out / "captures.json.gz").write_bytes(
        gzip.compress(json.dumps(captures).encode(), mtime=0)
    )
    (out / "runs.jsonl").write_text(
        "".join(json.dumps(r, sort_keys=True, allow_nan=False) + "\n" for r in rows)
    )
    (out / "metrics.json").write_text(
        json.dumps(metrics(folder, rows), indent=2, allow_nan=False) + "\n"
    )
    plate(folder, out / "plates")
