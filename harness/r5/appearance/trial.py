"""Local fixed-fixture pair. No delivery or imported scene writes."""

import json
import math
import os
from hashlib import sha256
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
LAB = HERE.parents[1]
INPUT = LAB / "r4/FX02"
HASHES = dict(
    source="1c6a718a18a6a995a2985b8c91f3e32399a23019ebd6636ac8e615fbaf8a6811",
    fbx="d273b7d9c22c13fa276a0f8a12904513d8d446ffef9fe5b922c20d3800fc2a0a",
)


def inputs():
    data = {}
    for key, digest in HASHES.items():
        raw = (INPUT / (key + ".json")).read_bytes()
        if sha256(raw).hexdigest() != digest:
            raise ValueError("unreviewed input")
        data[key] = json.loads(raw)
    return data["source"], data["fbx"]


def candidate(source, fbx):
    name = source["active"]
    selected = fbx["source_views"][name]
    matches = [
        key
        for key, view in fbx["observed_views"].items()
        if view["id"] == selected["id"]
    ]
    if (
        matches != [name]
        or fbx["mapping"]
        != dict(
            applied=False,
            approval="PENDING",
            candidate=name,
            authored_id=selected["id"],
        )
        or fbx["observed"]["active"] is not None
    ):
        raise ValueError("ambiguous binding")
    return dict(
        objects=fbx["observed"]["objects"],
        materials=fbx["source_materials"],
        view=selected,
    )


def launch(folder, engine, job):
    folder.mkdir(mode=0o700)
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


def check(engine, job, observation):
    import struct

    view = job["view"]
    expected = dict(id=view["id"], clip=view["clip"], world=view["world"], objects={})
    if engine == "cycles":
        expected.update(
            version="4.3.2",
            lens=view["lens"],
            sensor=view["sensor_mm"],
            projection="PERSP",
        )
    elif engine == "mitsuba":
        angle = math.degrees(2 * math.atan(view["sensor_mm"] / (2 * view["lens"])))
        expected.update(
            version="3.7.1",
            horizontal_fov=struct.unpack("f", struct.pack("f", angle))[0],
        )
    else:
        raise ValueError("engine")
    for obj in job["objects"]:
        mat = job["materials"][obj["material"]]
        expected["objects"][obj["name"]] = dict(
            vertices=obj["vertices"],
            faces=obj["faces"],
            material=obj["material"],
            rgb=mat["Base Color"][:3],
            coat=mat["Coat Weight"],
            roughness=mat["Roughness"],
            metallic=mat["Metallic"],
        )
    if json.dumps(observation, sort_keys=True, allow_nan=False) != json.dumps(
        expected, sort_keys=True, allow_nan=False
    ):
        raise ValueError("readback differs")


def run(root):
    import OpenEXR
    import numpy as np
    from PIL import Image

    source, fbx = inputs()
    job = candidate(source, fbx)
    root.mkdir(mode=0o700)
    gallery = []
    report = dict(inputs=HASHES, approval="PENDING", delivery="BLOCKED", engines={})
    for engine in ("cycles", "mitsuba"):
        row = {}
        frames = []
        for label, values in [
            ("importedCoat", fbx["observed_materials"]),
            ("authoredCoat", job["materials"]),
        ]:
            folder = root / (engine + "-" + label)
            scenario = dict(job, materials=values)
            capture = launch(folder, engine, scenario)
            check(engine, scenario, capture)
            image = OpenEXR.File(str(folder / "raw.exr")).channels()["RGB"].pixels
            if (
                image.shape != (180, 320, 3)
                or not np.isfinite(image).all()
                or not image.any()
            ):
                raise ValueError("empty or invalid frame")
            frames.append(image)
            row[label] = dict(
                capture=capture, rgb16=sha256(image.astype("<f2").tobytes()).hexdigest()
            )
        row["coatChangedPixels"] = int(np.any(frames[0] != frames[1], axis=2).sum())
        if not row["coatChangedPixels"]:
            raise ValueError("no response to coat")
        report["engines"][engine] = row
        gallery.append(np.hstack(frames))
    if inputs() != (source, fbx):
        raise ValueError("input drift")
    x = np.clip(np.vstack(gallery).astype(float), 0, 1)
    srgb = np.where(x <= 0.0031308, 12.92 * x, 1.055 * x ** (1 / 2.4) - 0.055)
    Image.fromarray(np.round(srgb * 255).astype("uint8")).save(root / "pair.png")
    (root / "evidence.json").write_text(
        json.dumps(report, sort_keys=True, indent=2, allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    run(Path(sys.argv[1]).resolve())
