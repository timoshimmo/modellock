"""Sequential CPU render pairs. Use new private directory per campaign."""

import json
import os
import random
import shutil
import subprocess
import sys
import time
from datetime import datetime, timezone
from hashlib import sha256
from pathlib import Path

if __package__:
    from .fixtures import VIEWS, job, texture
else:
    from fixtures import VIEWS, job, texture

HERE = Path(__file__).resolve().parent


def hashfile(path):
    return sha256(path.read_bytes()).hexdigest()


def plan(final=False):
    rng = random.Random(902)
    if final:
        pairs = [("FX02", "final", 911)]
    else:
        pairs = [
            (v, p, s)
            for s in [101, 202, 303]
            for p in ["draft", "preview"]
            for v in VIEWS
        ]
        rng.shuffle(pairs)
        pairs.insert(0, ("FX01", "draft", 1))
    for v, p, s in pairs:
        for engine in rng.sample(["cycles", "mitsuba"], 2):
            yield v, p, s, engine


def attempt(folder, v, p, s, engine):
    tag = f"{v}-{p}-{s}-{engine}"
    work = folder / tag
    work.mkdir(mode=0o700)
    data = job(v, p, s)
    (work / "job.json").write_text(json.dumps(data, sort_keys=True, allow_nan=False))
    if any(b["texture"] for b in data["boxes"]):
        shutil.copy(folder / "texture.png", work)
    script = HERE / (engine + "_worker.py")
    env = dict(
        PATH="/usr/bin:/bin",
        HOME=str(work),
        TMPDIR=str(work),
        LC_ALL="C.UTF-8",
        OPENBLAS_NUM_THREADS="1",
        OMP_NUM_THREADS="4",
    )
    if engine == "mitsuba":
        env["PYTHONPATH"] = str(Path(os.environ["MI_DEPS"]).resolve(strict=True))
        command = [sys.executable, "-BS", script]
    else:
        command = [
            "/usr/bin/blender",
            "-b",
            "--factory-startup",
            "--disable-autoexec",
            "-t",
            "4",
            "--python-exit-code",
            "1",
            "-P",
            script,
        ]
    row = dict(
        id=tag,
        view=v,
        profile=p,
        seed=s,
        engine=engine,
        job=hashfile(work / "job.json"),
        adapter=hashfile(script),
        texture=hashfile(work / "texture.png")
        if (work / "texture.png").exists()
        else None,
        boxes=len(data["boxes"]),
        lights=len(data["lights"]),
        start=datetime.now(timezone.utc).isoformat(),
    )
    start = time.monotonic()
    with (work / "worker.log").open("wb") as log:
        proc = subprocess.Popen(
            [sys.executable, "-IS", HERE / "limit.py", *command],
            cwd=work,
            env=env,
            stdin=subprocess.DEVNULL,
            stdout=log,
            stderr=subprocess.STDOUT,
            start_new_session=True,
        )
        deadline = start + 240
        while True:
            pid, status, usage = os.wait4(proc.pid, os.WNOHANG)
            if pid:
                break
            if time.monotonic() > deadline:
                os.killpg(proc.pid, 9)
                pid, status, usage = os.wait4(proc.pid, 0)
                break
            time.sleep(0.02)
        proc.returncode = os.waitstatus_to_exitcode(status)
    row.update(
        wall_s=time.monotonic() - start,
        cpu_s=usage.ru_utime + usage.ru_stime,
        peak_kib=usage.ru_maxrss,
        exit=proc.returncode,
    )
    if not proc.returncode:
        result = json.loads((work / "result.json").read_text())
        row.update(
            output=hashfile(work / "raw.exr"),
            bytes=(work / "raw.exr").stat().st_size,
            capture=hashfile(work / "result.json"),
            **{
                k: val
                for k, val in result.items()
                if k not in ("bounds", "sensor", "engine", "seed", "spp")
            },
        )
    return row


if __name__ == "__main__":
    folder = Path(sys.argv[1]).resolve()
    folder.mkdir(mode=0o700)
    texture(folder / "texture.png")
    with (folder / "runs.jsonl").open("x") as out:
        for args in plan("--final" in sys.argv):
            row = attempt(folder, *args)
            print(json.dumps(row, allow_nan=False), file=out, flush=True)
            print(row["id"], row["exit"], round(row["wall_s"], 2), flush=True)
            if row["exit"]:
                raise SystemExit("worker failed")
