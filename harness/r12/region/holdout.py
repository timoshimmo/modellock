"""Compare frozen 8-spp images to the disjoint seed 813 region."""

import json
from pathlib import Path
import sys
import numpy as np
from PIL import Image
from harness.r12.region import report as region
from harness.r12.full import report as full

HERE = region.HERE
base = region.base
require = region.require


def measure(engine, frame):
    import OpenEXR

    pinned = base.read(full.HERE / "evidence.json")["engines"][engine]
    path = full.HERE / f"{engine}.exr"
    require(base.digest(path.read_bytes()) == pinned["format"]["exr_sha256"])
    raw = OpenEXR.File(str(path)).channels()["RGB"].pixels
    png = full.HERE / f"{engine}.png"
    require(base.digest(png.read_bytes()) == pinned["display"])
    filtered = np.array(Image.open(png))
    reference = region.display(frame)
    return dict(
        raw=base.compare(full.encode(raw[full.ROI]), reference),
        filtered=base.compare(filtered[full.ROI], reference),
    )


def generate(root, out):
    import OpenEXR

    out.mkdir(mode=0o700)
    report = dict(
        delivery="BLOCKED", seed=813, job=region.key(region.job(813)), engines={}
    )
    usage = {}
    for engine in region.ENGINES:
        folder = root / engine
        request = base.read(folder / "job.json")
        require(region.key(request) == report["job"])
        capture = base.read(folder / "capture.json")
        require(region.key(capture["region"]) == region.key(region.expected(engine)))
        observed = base.capture(request, engine, capture)
        prior = base.read(HERE / "evidence.json")["engines"][engine]
        require(region.key(observed) == region.key(prior["capture"]))
        require((folder / "worker.py").read_text() == region.worker(engine))
        u = base.read(folder / "usage.json")
        require(
            u["engine"] == engine
            and u["job"] == report["job"]
            and 0 < u["seconds"] < 540
            and u["peak_rss_kib"] > 0
        )
        usage[engine] = u
        exr = OpenEXR.File(str(folder / "813.exr"))
        require(
            all(
                np.array(exr.header()[k]).tolist() == prior["windows"][k]
                for k in ("dataWindow", "displayWindow")
            )
        )
        pixels = exr.channels()["RGB"].pixels
        scores = measure(engine, pixels)
        raw = pixels.astype("<f2").tobytes()
        require(base.digest(raw) != prior["rgb16"])
        (out / f"{engine}.rgb16").write_bytes(raw)
        report["engines"][engine] = dict(rgb16=base.digest(raw), scores=scores)
    for name, obj in (("evidence", report), ("usage", usage)):
        (out / f"{name}.json").write_text(
            json.dumps(obj, allow_nan=False, sort_keys=True, indent=2) + "\n"
        )


if __name__ == "__main__":
    generate(*map(Path, sys.argv[1:]))
