"""Compare reduced-raster object labels. Camera selection stays unresolved."""

from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

from PIL import Image
import numpy as np

HERE = Path(__file__).resolve().parent
LAB = HERE.parents[1]
CASES = ("control", "shift", "crop")
PHASES = ("source", "imported", "staged")


def require(condition):
    if not condition:
        raise ValueError("unresolved camera evidence")


def baseline():
    raw = (LAB / "r10/camera/evidence.json").read_bytes()
    require(
        sha256(raw).hexdigest()
        == "23ad803b2808fe96ba514d9594b6bee62e8f89c7f1ba231fc0fbde31569fb862"
    )
    return json.loads(raw)


def size(spec):
    w, h = [v * spec["percent"] // 500 for v in spec["resolution"]]
    if spec["crop"] and spec["border"]:
        x, y, u, v = spec["region"]
        w, h = int(w * u) - int(w * x), int(h * v) - int(h * y)
    return w, h


def frame(path, spec, palette):
    with Image.open(path) as im:
        require(im.mode == "RGB" and im.size == size(spec))
        colors = im.getcolors(maxcolors=len(palette))
        require(
            colors is not None
            and len(colors) > 1
            and all(c in palette for _, c in colors)
        )
        return im.copy(), dict(
            size=list(im.size),
            rgb8=sha256(im.tobytes()).hexdigest(),
            counts={palette[c]: n for n, c in colors},
        )


def summarize(root, observed):
    prior = baseline()
    require(
        json.dumps(observed, sort_keys=True, allow_nan=False)
        == json.dumps(prior["cases"], sort_keys=True)
    )
    labels = json.loads((root / "labels.json").read_bytes())
    palette = {tuple(c): k for k, c in labels.items()}
    require(len(palette) == len(labels) == 12)
    rows = {}
    for case in CASES:
        rows[case] = {}
        for phase in PHASES:
            spec = observed[case][phase]
            image, data = frame(root / f"{case}-{phase}.png", spec, palette)
            if phase == "source":
                source = image
            normalized = image.resize(source.size, Image.Resampling.NEAREST)
            delta = np.any(np.array(normalized) != np.array(source), axis=2)
            rows[case][phase] = dict(
                **data,
                compared_pixels=delta.size,
                changed_labels=int(delta.sum()),
                camera_changes=prior["measurements"][case][phase]["changed"],
            )
    return dict(delivery="BLOCKED", labels=labels, frames=rows)


def run():
    require(
        sha256((LAB / "r7/fbx/job.py").read_bytes()).hexdigest()
        == "acd8a3574ebac4dce8076078bdab08b1d42cfc9ccb093d4cc8ff626b49e1ac62"
    )
    with TemporaryDirectory() as d:
        root = Path(d) / "room"
        root.mkdir(mode=0o700)
        with (Path(d) / "log").open("xb") as log:
            subprocess.run(
                [
                    sys.executable,
                    "-IS",
                    LAB / "lab06/worker.py",
                    "/usr/bin/blender",
                    "-b",
                    "--factory-startup",
                    "--disable-autoexec",
                    "-t",
                    "1",
                    "--python-exit-code",
                    "1",
                    "-P",
                    HERE / "worker.py",
                ],
                cwd=root,
                env=dict(
                    HOME=d, TMPDIR=d, PATH="/usr/bin:/bin", OPENBLAS_NUM_THREADS="1"
                ),
                stdout=log,
                stderr=subprocess.STDOUT,
                check=True,
                timeout=130,
            )
        return summarize(root, json.loads((root / "observations.json").read_bytes()))


if __name__ == "__main__":
    print(json.dumps(run(), sort_keys=True, indent=2, allow_nan=False))
