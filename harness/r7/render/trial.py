"""R6 control to paired offline CPU workers."""

import os
import math
from pathlib import Path
import json
from hashlib import sha256
import sys
import struct
import subprocess
from itertools import product
import runpy

HERE = Path(__file__).resolve().parent
LAB = HERE.parents[1]
ORACLE = LAB / "r6/oracle"
SOURCE = "cdb5ce6d0a37919e598d7ba199aa2f0822a50699550b3e37cc2058c57d119a76"


def f(x):
    return struct.unpack("f", struct.pack("f", x))[0]


def digest(x):
    return sha256(json.dumps(x, sort_keys=True, allow_nan=False).encode()).hexdigest()


def source():
    raw = (ORACLE / "evidence.json").read_bytes()
    if sha256(raw).hexdigest() != SOURCE:
        raise ValueError("oracle")
    return json.loads(raw)["designs"]["FX02"]


def build():
    d = source()
    a = d["appearance"]
    points = {k: [x / 1000 for x in v] for k, v in d["points"].items()}
    bounds = {
        k: [points[k + ".min"], points[k + ".max"]] for k in d["inventory"]["solids"]
    }
    swatches = {}
    for k, v in a["swatches"].items():
        swatches[k] = dict(
            color=[((x / 255 + 0.055) / 1.055) ** 2.4 for x in v["rgb8"]],
            metallic=v["metallic"],
            roughness=v.get("roughness", 0.5),
            texture="roughness.png" if k == "oak" else "",
        )
    swatches["chart"] = dict(swatches["plaster"], texture="chart.png")
    objects = {}
    for k, (lo, hi) in bounds.items():
        corners = [
            [f((lo, hi)[b][i]) for i, b in enumerate(bits)]
            for bits in product((0, 1), repeat=3)
        ]
        for idx, face in enumerate(
            [
                (0, 4, 5, 1),
                (2, 3, 7, 6),
                (0, 1, 3, 2),
                (4, 6, 7, 5),
                (0, 2, 6, 4),
                (1, 5, 7, 3),
            ]
        ):
            chart = k == "rear" and idx == 0
            obj = objects.setdefault(
                "chart" if chart else k.replace(".", "_"),
                dict(
                    vertices=[],
                    faces=[],
                    uv=[],
                    material="chart" if chart else a["slots"][k],
                ),
            )
            n = len(obj["vertices"])
            obj["vertices"].extend([corners[i] for i in face])
            obj["uv"].extend([[0.0, 0.0], [1.0, 0.0], [1.0, 1.0], [0.0, 1.0]])
            obj["faces"].extend([[n, n + 1, n + 2], [n, n + 2, n + 3]])
    light = [1, 0.62, 0.33]
    watts = 800 / 683 / sum(x * y for x, y in zip(light, [0.2126, 0.7152, 0.0722]))
    return bounds, dict(
        objects=objects,
        swatches=swatches,
        resolution=[288, 192],
        eye=points["eye"],
        target=points["target"],
        lamp=points["lamp"],
        light=light,
        watts=watts,
        samples=24,
        seeds=[101, 202],
    )


def assets(folder):
    from PIL import Image
    from io import BytesIO

    bitmap = runpy.run_path(str(ORACLE / "controls.py"))["bitmap"]
    for k, v in source()["appearance"]["assets"].items():
        b = bitmap(k)
        if sha256(b).hexdigest() != v["sha256"]:
            raise ValueError("asset")
        Image.open(BytesIO(b)).save(folder / (k + ".png"))


def launch(folder, engine, job):
    folder.mkdir(mode=0o700)
    assets(folder)
    cmd = [sys.executable, "-IS", LAB / "lab09/limit.py"]
    env = dict(
        HOME=str(folder),
        TMPDIR=str(folder),
        PATH="/usr/bin:/bin",
        LC_ALL="C.UTF-8",
        OMP_NUM_THREADS="1",
        OPENBLAS_NUM_THREADS="1",
    )
    if engine == "cycles":
        cmd += [
            "/usr/bin/blender",
            "-b",
            "--factory-startup",
            "--disable-autoexec",
            "-t",
            "2",
            "--python-exit-code",
            "1",
            "-P",
            HERE / "cycles.py",
        ]
    else:
        env["PYTHONPATH"] = str(Path(os.environ["MI_DEPS"]).resolve(strict=True))
        cmd += [sys.executable, "-BS", HERE / "mits.py"]
    payload = json.dumps(job, allow_nan=False)
    (folder / "job.json").write_text(payload)
    with (folder / "log").open("xb") as log:
        subprocess.run(
            cmd,
            cwd=folder,
            env=env,
            stdout=log,
            stderr=subprocess.STDOUT,
            check=True,
            timeout=150,
        )
    if (folder / "job.json").read_text() != payload:
        raise ValueError("job drift")
    return json.loads((folder / "capture.json").read_bytes())


def check(job, engine, record):
    pose = record["world"]
    angle = 2 * math.atan(18 / 14)
    if (
        record["version"] != {"cycles": "4.3.2", "mitsuba": "3.7.1"}[engine]
        or record["view"] != "Primary"
        or record["clip"] != [f(0.1), 10.0]
        or record["objects"] != job["objects"]
    ):
        raise ValueError("readback")
    ideal = [
        [1.0, 0.0, 0.0, 3.0],
        [0.0, 0.0, -1.0, f(0.65)],
        [0.0, 1.0, 0.0, 1.5],
        [0.0, 0.0, 0.0, 1.0],
    ]
    expected = [row[:] for row in ideal]
    if engine == "cycles":
        expected[1][1] = expected[2][2] = f(math.cos(f(math.pi / 2)))
    if (
        pose != expected
        or record["fov"]
        != {"cycles": f(angle), "mitsuba": math.radians(f(math.degrees(angle)))}[engine]
    ):
        raise ValueError(("pose", pose, expected, record["fov"], angle, f(angle)))
    return dict(
        version=record["version"],
        clip=record["clip"],
        world=pose,
        fov=record["fov"],
        fov_delta_radians=record["fov"] - angle,
        objects=digest(record["objects"]),
    )


def framing(bounds):
    projected = []
    for key, (lo, hi) in bounds.items():
        if key.startswith("unit") or key == "rear":
            for x, y, z in product(*zip(lo, hi)):
                depth = y - 0.65
                if not 0.1 <= depth <= 10:
                    raise ValueError("depth")
                projected.append(
                    [
                        0.5 + (x - 3) * 14 / (36 * depth),
                        0.5 + (z - 1.5) * 14 / (24 * depth),
                    ]
                )
    if any(not 0 < n < 1 for xy in projected for n in xy):
        raise ValueError("cropped")
    return [list(map(min, zip(*projected))), list(map(max, zip(*projected)))]


def summarize(root, candidate=None):
    import OpenEXR
    import numpy as np
    from PIL import Image

    bounds, job = build() if candidate is None else candidate
    report = dict(
        bounds=bounds,
        oracle=SOURCE,
        job=digest(job),
        approval="PENDING",
        delivery="BLOCKED",
        projected_rear_and_benches=framing(bounds),
        engines={},
    )
    plate = []
    for engine in ("cycles", "mitsuba"):
        folder = root / engine
        result = check(job, engine, json.loads((folder / "capture.json").read_bytes()))
        frames = []
        for seed in job["seeds"]:
            image = OpenEXR.File(str(folder / f"{seed}.exr")).channels()["RGB"].pixels
            if (
                image.shape != (192, 288, 3)
                or not np.isfinite(image).all()
                or not image.any()
            ):
                raise ValueError("image")
            frames.append(image.astype(float))
        delta = np.abs(frames[0] - frames[1])
        linear = np.mean(frames, axis=0) * 32
        plate.append(linear)
        result.update(
            seed_mae=float(np.mean(delta)),
            seed_p95=float(np.percentile(delta, 95)),
            clipped_pixels=int(np.any(linear > 1, axis=2).sum()),
            rgb16=[
                sha256(frame.astype("<f2").tobytes()).hexdigest() for frame in frames
            ],
        )
        report["engines"][engine] = result
    x = np.clip(np.hstack(plate), 0, 1)
    srgb = np.where(x <= 0.0031308, 12.92 * x, 1.055 * x ** (1 / 2.4) - 0.055)
    Image.fromarray(np.round(srgb * 255).astype("uint8")).save(root / "pair.png")
    (root / "evidence.json").write_text(
        json.dumps(report, indent=2, sort_keys=True, allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    root = Path(sys.argv[1])
    root.mkdir(mode=0o700)
    for engine in ("mitsuba", "cycles"):
        launch(root / engine, engine, build()[1])
    summarize(root)
