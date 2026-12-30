"""Fixed additional Cycles regions, trusted synthetic scene only."""

import json
import subprocess
import sys
from pathlib import Path

from harness.r12.region.run import job, trial, worker

OFFSETS = ((420, 180), (840, 810), (1140, 360))


def request(x, y):
    if (x, y) not in OFFSETS:
        raise ValueError("unknown control")
    return dict(job(), region=[x, y, 120, 90], seeds=[913])


def launch(root):
    for x, y in OFFSETS:
        folder = root / f"{x}-{y}"
        folder.mkdir(mode=0o700, parents=True)
        script = folder / "worker.py"
        script.write_text(worker("cycles"))
        (folder / "job.json").write_text(json.dumps(request(x, y), allow_nan=False))
        with (folder / "log").open("xb") as log:
            subprocess.run(
                [
                    sys.executable,
                    "-IS",
                    trial.LAB / "lab09/limit.py",
                    "/usr/bin/blender",
                    "-b",
                    "--factory-startup",
                    "--disable-autoexec",
                    "-t",
                    "2",
                    "--python-exit-code",
                    "1",
                    "-P",
                    script,
                ],
                cwd=folder,
                env=dict(
                    PATH="/usr/bin:/bin",
                    TMPDIR=str(folder),
                    HOME=str(folder),
                    LC_ALL="C.UTF-8",
                    OMP_NUM_THREADS="1",
                    OPENBLAS_NUM_THREADS="1",
                ),
                timeout=540,
                check=True,
                stdout=log,
                stderr=subprocess.STDOUT,
            )


if __name__ == "__main__":
    launch(Path(sys.argv[1]).resolve())
