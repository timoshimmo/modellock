"""Inspect generated FX02 before and after each real render in the same worker."""

from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from harness.r8.materials import probe
from harness.r7.assurance.bind import bind, inputs
from harness.r7.render import trial

HERE = Path(__file__).resolve().parent
ADAPTERS = {
    "cycles": (
        "cycles.py",
        "c8ed051abcff77027ce87a372dd6cfabfdf7ee1270dbf398ab04b40889f60149",
        "if bpy.ops.render.render(",
    ),
    "mitsuba": (
        "mits.py",
        "ca27d2a614fcfe75147d3471bfadac1126188d0f0a4a1915cb2bd65086721dbf",
        "image = mi.render(",
    ),
}


def instrument(engine):
    filename, pin, anchor = ADAPTERS[engine]
    raw = (trial.HERE / filename).read_bytes()
    if sha256(raw).hexdigest() != pin:
        raise ValueError("adapter changed")
    # Insert calls around the original per-seed render block in a private copy.
    # Post follows the adapter's successful write and geometry / camera check.
    source = raw.decode()
    before = "    " + anchor
    after = 'Path("capture.json").write_text'
    worker = str(probe.HERE / "worker.py")
    reader = "cycles" if engine == "cycles" else "mits"
    sample_count = "s.cycles.samples" if engine == "cycles" else 'job["samples"]'
    header = f"""
import runpy
_read = runpy.run_path({worker!r})[{reader!r}]
_records = []
def _inspect(phase):
    materials, lights = _read(globals())
    _records.append(dict(seed=seed, phase=phase, samples={sample_count}, runtime=dict(materials=materials, lights=lights)))
"""
    source = source.replace(before, '    _inspect("before")\n' + before).replace(
        after, '    _inspect("after")\n' + after
    )
    return (
        header
        + source
        + '\nPath("live.json").write_text(json.dumps(_records,allow_nan=False))\n'
    )


def launch(engine, folder, job):
    folder.mkdir(mode=0o700)
    trial.assets(folder)
    payload = json.dumps(job, allow_nan=False)
    (folder / "job.json").write_text(payload)
    (folder / "live.py").write_text(instrument(engine))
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
            "2",
            "--python-exit-code",
            "1",
            "-P",
            folder / "live.py",
        ]
    else:
        env["PYTHONPATH"] = str(Path(os.environ["MI_DEPS"]).resolve(strict=True))
        cmd += [sys.executable, "-BS", folder / "live.py"]
    subprocess.run(cmd, check=True, env=env, cwd=folder, stdout=sys.stderr, timeout=360)
    if (folder / "job.json").read_text() != payload:
        raise ValueError("job drift")


def summarize(engine, records):
    job = bind(*inputs())
    runtime = probe.expected(engine)
    expected = [
        dict(
            seed=seed,
            phase=phase,
            samples=job["samples"],
            runtime=runtime,
        )
        for seed in job["seeds"]
        for phase in ("before", "after")
    ]
    if trial.digest(records) != trial.digest(expected):
        raise ValueError("incomplete or changed live material or light data")
    return [
        dict(
            seed=r["seed"],
            phase=r["phase"],
            samples=r["samples"],
            runtime=trial.digest(r["runtime"]),
        )
        for r in records
    ]


def collect(engine, folder):
    import OpenEXR

    job = bind(*inputs())
    launch(engine, folder, job)
    capture = trial.check(
        job, engine, json.loads((folder / "capture.json").read_bytes())
    )
    observations = summarize(engine, json.loads((folder / "live.json").read_bytes()))
    hashes = []
    for seed in job["seeds"]:
        pixels = OpenEXR.File(str(folder / f"{seed}.exr")).channels()["RGB"].pixels
        if pixels.shape != (192, 288, 3) or pixels.dtype.name != "float16":
            raise ValueError("frame format")
        hashes.append(sha256(pixels.astype("<f2").tobytes()).hexdigest())
    return dict(
        adapter=ADAPTERS[engine][1],
        capture=capture,
        observations=observations,
        rgb16=hashes,
    )


def validate(report):
    baseline = json.loads((probe.HERE.parent / "quality/evidence.json").read_bytes())
    materials = json.loads((probe.HERE / "evidence.json").read_bytes())
    job = bind(*inputs())
    expected = dict(delivery="BLOCKED", job=trial.digest(job), engines={})
    for engine in ADAPTERS:
        profile = baseline["profiles"][engine + "-24"]
        runtime = materials["engines"][engine]["runtime"]
        records = [
            dict(seed=seed, phase=phase, samples=24, runtime=runtime)
            for seed in job["seeds"]
            for phase in ("before", "after")
        ]
        expected["engines"][engine] = dict(
            adapter=ADAPTERS[engine][1],
            capture=profile["capture"],
            observations=summarize(engine, records),
            rgb16=profile["rgb16"],
        )
    if trial.digest(expected) != trial.digest(report):
        raise ValueError("live replay drift")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as d:
        result = dict(
            delivery="BLOCKED",
            job=trial.digest(bind(*inputs())),
            engines={key: collect(key, Path(d) / key) for key in ADAPTERS},
        )
        validate(result)
        print(json.dumps(result, sort_keys=True, indent=2, allow_nan=False))
