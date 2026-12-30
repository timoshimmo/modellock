"""Launch fresh private synthetic roundtrips and compare with recorded observations."""

from hashlib import sha256
from pathlib import Path
import subprocess
import sys
import json

HERE = Path(__file__).resolve().parent


def replay(root):
    root.mkdir(mode=0o700)
    inventory = {}
    results = {}
    for case in ("FX01", "FX02"):
        folder = root / case
        folder.mkdir()
        subprocess.run(
            [
                sys.executable,
                "-IS",
                HERE.parents[1] / "lab06/worker.py",
                "/usr/bin/blender",
                "-b",
                "--factory-startup",
                "--disable-autoexec",
                "-t",
                "1",
                "--python-exit-code",
                "1",
                "-P",
                HERE / "job.py",
                "--",
                case,
            ],
            cwd=folder,
            env=dict(PATH="/usr/bin:/bin", OPENBLAS_NUM_THREADS="1", HOME=str(root)),
            check=True,
            timeout=90,
        )
        inventory[case] = {}
        for path in sorted(folder.iterdir()):
            raw = path.read_bytes()
            inventory[case][path.name] = dict(
                bytes=len(raw), sha256=sha256(raw).hexdigest()
            )
        results[case] = json.loads((folder / "report.json").read_bytes())
    for name, obj in (("evidence", results), ("inventory", inventory)):
        (root / f"{name}.json").write_text(
            json.dumps(obj, allow_nan=False, sort_keys=True, indent=2) + "\n"
        )
    return results


if __name__ == "__main__":
    if replay(Path(sys.argv[1]).resolve()) != json.loads(
        (HERE / "evidence.json").read_bytes()
    ):
        raise ValueError("observation drift")
