"""Start bounded lab workers with private directories and fixed inputs."""

from pathlib import Path
import os
import shutil
import subprocess
import sys

HERE = Path(__file__).resolve().parent
LIMIT = HERE.parents[1] / "lab09/limit.py"


def launch(folder, archive, engine, mode):
    folder.mkdir(mode=0o700)
    for name in ("model.fbx", "texture.png", "baseline.json"):
        shutil.copyfile(archive / name, folder / name)
        (folder / name).chmod(0o400)
    env = dict(
        HOME=str(folder),
        TMPDIR=str(folder),
        PATH="/usr/bin:/bin",
        LC_ALL="C.UTF-8",
        OMP_NUM_THREADS="1",
        OPENBLAS_NUM_THREADS="1",
    )
    if engine == "cycles":
        cmd = [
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
            "--",
            mode,
        ]
    elif engine == "mitsuba":
        env["PYTHONPATH"] = str(Path(os.environ["MI_DEPS"]).resolve(strict=True))
        cmd = [sys.executable, "-BS", HERE / "mi_worker.py", mode]
    else:
        raise ValueError("engine")
    with (folder / "log").open("xb") as log:
        subprocess.run(
            [sys.executable, "-IS", LIMIT, *cmd],
            env=env,
            cwd=folder,
            stdout=log,
            stderr=subprocess.STDOUT,
            check=True,
            timeout=90,
        )
