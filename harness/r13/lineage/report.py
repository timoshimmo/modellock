"""Replay fixed, trusted FX04A archives. No external files or gate transitions."""

import json
import os
from pathlib import Path

import numpy as np
from PIL import Image

from harness.r10.views.scenes import scene, key, ENGINES
from harness.r12.full import report as full
from harness.r12.region import report as region, holdout

base = full.base
ROOT = Path(__file__).resolve().parents[3]
PIN = "6978035cea208de29efd85dcccfcdd291e6285df90f917c9f119a3c0b69132f9"
REPEAT = region.HERE / "repeat"


def require(condition, context):
    if not condition:
        raise ValueError(f"R13 lineage mismatch: {context}")


def pinned(path, expected):
    require(path.is_file() and not path.is_symlink(), path)
    data = path.read_bytes()
    require(base.digest(data) == expected, path)
    return data


def archives():
    # Check each manifest before reading paths. Only visit archived lab folders.
    expected = PIN
    for stage, groups in [
        (12, ("full", "region", "colour")),
        (11, ("preview",)),
        (10, ("views",)),
    ]:
        prefix = f"harness/r{stage}/"
        data = pinned(ROOT / prefix / "evidence.sha256", expected)
        entries = {
            name: digest
            for digest, name in (
                line.split("  ", 1) for line in data.decode().splitlines()
            )
        }
        for name, digest in entries.items():
            if name.startswith(tuple(prefix + group + "/" for group in groups)):
                pinned(ROOT / name, digest)
        if stage > 10:
            expected = entries[f"harness/r{stage - 1}/evidence.sha256"]


def records(folder):
    return base.read(folder / "evidence.json"), base.read(folder / "usage.json")


def link(engine, source, frame, crop, repeat):
    full_report, full_usage = frame
    primary, primary_usage = crop
    held, held_usage = repeat
    row = full_report["engines"][engine]
    target = primary["engines"][engine]
    second = held["engines"][engine]
    origin = scene("FX04A")
    job = full.job()
    require(key(origin) == source["job"], "source")
    require(
        key(job) == key(dict(origin, resolution=[1920, 1080], samples=8, seeds=[812])),
        "camera/job",
    )
    require(
        full_report["approval"] == "PENDING"
        and all(
            report["delivery"] == "BLOCKED" for report in (full_report, primary, held)
        ),
        "scope",
    )
    fmt = row["format"]
    require(
        fmt["engine"] == engine
        and fmt["job"] == key(job)
        and fmt["delivery"] == "BLOCKED",
        "frame",
    )
    require(
        primary["bounds"] == [870, 270, 180, 135]
        and primary["profile"] == "PREVIEW_REGION"
        and held["seed"] == 813,
        "region",
    )
    require(key(target["capture"]) == key(source["capture"]), "capture")
    require(key(target["settings"]) == key(region.expected(engine)), "settings")
    require(target["worker"] == base.digest(region.worker(engine).encode()), "worker")
    require(
        target["rgb16"] == row["measures"]["region_rgb16"] != second["rgb16"], "target"
    )
    for seed, report, usage in [(812, primary, primary_usage), (813, held, held_usage)]:
        request = dict(job, region=primary["bounds"], samples=128, seeds=[seed])
        require(report["job"] == key(request) == key(region.job(seed)), "region job")
        check_usage(usage[engine], engine, report["job"])
    check_usage(full_usage[engine]["render"], engine, key(job))
    return dict(
        capture=key(source["capture"]),
        full_job=fmt["job"],
        exr=fmt["exr_sha256"],
        rgb16=fmt["rgb16"],
        display=row["display"],
        measures=key(row["measures"]),
        region_812=dict(job=primary["job"], rgb16=target["rgb16"]),
        region_813=dict(
            job=held["job"], rgb16=second["rgb16"], scores=key(second["scores"])
        ),
    )


def check_usage(usage, engine, job):
    require(
        usage["job"] == job
        and usage["engine"] == engine
        and 0 < usage["seconds"] < 540
        and usage["peak_rss_kib"] > 0,
        "usage",
    )


def check_png(path, digest, values):
    pinned(path, digest)
    with Image.open(path) as image:
        require(
            image.mode == "RGB"
            and image.info["srgb"] == 0
            and np.array_equal(np.asarray(image), values),
            path,
        )


def replay():
    import OpenEXR
    from harness.r12.colour.exr import verify

    archives()
    prior = base.read(base.HERE / "evidence.json")
    frame, crop, repeat = map(records, (full.HERE, region.HERE, REPEAT))
    require(frame[0]["oidn"] == prior["oidn"], "filter")
    pinned(Path(os.environ["OIDN_LIB"]).resolve(strict=True), prior["oidn"])
    links = {
        e: link(e, prior["views"]["FX04A"][e], frame, crop, repeat) for e in ENGINES
    }
    details, plates, regions = [], [], []
    for engine, receipt in links.items():
        path = full.HERE / f"{engine}.exr"
        pixels = OpenEXR.File(str(path)).channels()["RGB"].pixels
        row = frame[0]["engines"][engine]
        require(
            key(verify(path, pixels, receipt["full_job"], engine, 8))
            == key(row["format"]),
            "EXR",
        )
        filtered = full.denoise(pixels)
        check_png(path.with_suffix(".png"), receipt["display"], full.encode(filtered))
        targets = []
        for folder, seed in [(region.HERE, 812), (REPEAT, 813)]:
            data = pinned(
                folder / f"{engine}.rgb16", receipt[f"region_{seed}"]["rgb16"]
            )
            targets.append(np.frombuffer(data, dtype="<f2").reshape(135, 180, 3))
        measures, detail, plate = full.assess(pixels, filtered, targets[0], engine)
        require(key(measures) == receipt["measures"], "metrics")
        require(
            key(holdout.measure(engine, targets[1])) == receipt["region_813"]["scores"],
            "holdout",
        )
        details.append(detail)
        plates.append(plate)
        regions.append(region.display(targets[0]))
    check_png(region.HERE / "pair.png", crop[0]["plate"], np.hstack(regions))
    require(key(base.compare(*regions)) == key(crop[0]["display_gap"]), "pair")
    for name, parts in [("comparison", plates), ("detail", details)]:
        check_png(full.HERE / f"{name}.png", frame[0][name], np.vstack(parts))
    return dict(
        scope="LOCAL_SYNTHETIC_REPLAY",
        delivery="BLOCKED",
        approval="PENDING",
        r12_manifest=PIN,
        source_job=key(scene("FX04A")),
        oidn=prior["oidn"],
        engines=links,
    )


if __name__ == "__main__":
    print(json.dumps(replay(), sort_keys=True, indent=2, allow_nan=False))
