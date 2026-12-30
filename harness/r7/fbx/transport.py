"""Only generate synthetic inputs here. Never open a caller-provided export."""

from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent


def run():
    with tempfile.TemporaryDirectory() as d:
        work = Path(d)

        def launch(folder, job, *args):
            folder.mkdir(exist_ok=True)
            cmd = [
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
                HERE / job,
                "--",
                *args,
            ]
            subprocess.run(
                cmd,
                cwd=folder,
                env=dict(PATH="/usr/bin:/bin", OPENBLAS_NUM_THREADS="1", HOME=d),
                stdout=sys.stderr,
                check=True,
                timeout=135,
            )

        source = work / "source"
        archive = work / "archive"
        launch(source, "job.py", "FX02")
        source.rename(archive)
        results = {}
        for mode in ("embedded", "relative"):
            folder = work / mode
            folder.mkdir()
            data = (archive / (mode + ".fbx")).read_bytes()
            digest = sha256(data).hexdigest()
            (folder / "only.fbx").write_bytes(data)
            launch(folder, "isolated.py", mode, digest)
            results[mode] = json.loads((folder / "result.json").read_text())
            results[mode]["source"] = digest
        return results


if __name__ == "__main__":
    print(json.dumps(run(), sort_keys=True, indent=2))
