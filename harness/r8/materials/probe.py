"""Local synthetic R7 graph rehearsal, no renderer samples."""

import json
from pathlib import Path
import os
import math
import sys
import subprocess
import tempfile
from hashlib import sha256

from harness.r7.assurance.bind import bind, inputs
from harness.r7.render import trial

HERE = Path(__file__).resolve().parent
PINS = {
    "cycles": {
        "chart": "562073149bbfccdf8fc7ebac6eb873c7b9509ded67224ea5f702aa978fd06aae",
        "oak": "d4c978fb98660b5818574752b03df46da67dd53779ebde9bcdd20fd1b5609542",
    },
    "mitsuba": {
        "chart": "4c464cfbafa3a99659e3c0092928979b4e110e011daa5fa1fba99b0d8e72980e",
        "oak": "9137831f85f376e2dad7ef0d08324f38442ae13baac313d178dd0aa09bec5bf6",
    },
}


def expected(engine):
    if engine not in PINS:
        raise ValueError("unknown engine")
    job = bind(*inputs())
    f = trial.f
    pos = list(map(f, job["lamp"]))
    cy = engine == "cycles"
    lamp = (
        dict(
            position=pos,
            kind="POINT",
            color=list(map(f, job["light"])),
            power=f(job["watts"]),
            radius=0.0,
        )
        if cy
        else dict(
            position=pos,
            kind="PointLight",
            intensity=[f(x * job["watts"] / (4 * math.pi)) for x in job["light"]],
        )
    )
    rows = {}
    for name, obj in job["objects"].items():
        slot = obj["material"]
        mat = job["swatches"][slot]
        row = {
            "slot": slot,
            "Base Color": list(map(f, mat["color"])),
            "Metallic": f(mat["metallic"]),
            "Roughness": f(mat["roughness"]),
        }
        if slot in ("chart", "oak"):
            chart = slot == "chart"
            pixels = bytes(
                c
                for y in range(8)
                for x in range(8)
                for c in (
                    (32 * x, 32 * y, 255 * ((x + y) % 2))
                    if chart
                    else (32 * x + 16,) * 3
                )
            )
            row["Base Color" if chart else "Roughness"] = dict(
                space=("sRGB" if chart else "Non-Color")
                if cy
                else ("linearized sRGB" if chart else "raw"),
                sampling=["Closest", "EXTEND"] if cy else ["nearest", "clamp"],
                decoded8=sha256(pixels).hexdigest(),
                buffer=PINS[engine][slot],
            )
        rows[name] = row
    return dict(materials=rows, lights=[lamp])


def verify(engine, data):
    if trial.digest(data) != trial.digest(expected(engine)):
        raise ValueError("unrecognized light, shader, binding or texture")
    return "MATCHED_SUBSET"


def launch(engine, folder):
    folder.mkdir(mode=0o700)
    trial.assets(folder)
    job = bind(*inputs())
    job["seeds"] = []
    (folder / "job.json").write_text(json.dumps(job, allow_nan=False))
    env = dict(
        PATH="/usr/bin:/bin",
        HOME=str(folder),
        TMPDIR=str(folder),
        LC_ALL="C.UTF-8",
        OPENBLAS_NUM_THREADS="1",
        OMP_NUM_THREADS="1",
    )
    cmd = [sys.executable, "-IS", trial.LAB / "lab09/limit.py"]
    if engine == "cycles":
        cmd += [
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
            "--",
            engine,
        ]
    else:
        env["PYTHONPATH"] = str(Path(os.environ["MI_DEPS"]).resolve(strict=True))
        cmd += [sys.executable, "-BS", HERE / "worker.py", engine]
    subprocess.run(cmd, check=True, env=env, cwd=folder, stdout=sys.stderr, timeout=120)
    capture = json.loads((folder / "capture.json").read_bytes())
    trial.check(job, engine, capture)
    runtime = json.loads((folder / "runtime.json").read_bytes())
    return dict(
        version=capture["version"], state=verify(engine, runtime), runtime=runtime
    )


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as d:
        report = {k: launch(k, Path(d) / k) for k in PINS}
        print(
            json.dumps(
                dict(
                    engines=report,
                    delivery="BLOCKED",
                    job=trial.digest(bind(*inputs())),
                ),
                sort_keys=True,
                indent=2,
            )
        )
