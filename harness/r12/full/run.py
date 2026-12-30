"""Fixed synthetic full-frame diagnostic. No external input."""

import json
from pathlib import Path
import sys
from harness.r10.views.run import launch
from harness.r11.preview.run import require
from harness.r10.views.scenes import scene, ENGINES, key
from harness.r10.views import report as base


def job():
    original = scene("FX04A")
    prior = base.read(base.HERE / "evidence.json")["views"]["FX04A"]
    require(all(key(original) == prior[e]["job"] for e in ENGINES))
    return dict(original, resolution=[1920, 1080], samples=8, seeds=[812])


def inspect(folder, engine):
    data = job()
    require(key(base.read(folder / "job.json")) == key(data))
    require((folder / "worker.py").read_text() == base.adapter(engine))
    observed = base.capture(data, engine, base.read(folder / "capture.json"))
    require(
        key(observed)
        == key(
            base.read(base.HERE / "evidence.json")["views"]["FX04A"][engine]["capture"]
        )
    )
    usage = base.read(folder / "usage.json")
    require(usage["engine"] == engine and usage["job"] == key(data))
    require(0 < usage["seconds"] < 540 and usage["peak_rss_kib"] > 0)
    return {
        name: base.digest((folder / name).read_bytes())
        for name in ("job.json", "worker.py", "capture.json", "usage.json", "812.exr")
    }


if __name__ == "__main__":
    root = Path(sys.argv[1]).resolve()
    engine = sys.argv[2]
    require(engine in ENGINES)
    folder = root / engine
    launch(folder, job(), engine)
    with (folder / "receipt.json").open("x") as f:
        json.dump(inspect(folder, engine), f, sort_keys=True)
