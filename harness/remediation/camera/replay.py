"""Run the unmodified synthetic 06 campaign, privately retaining its FX02 bytes."""

import json
import sys
from hashlib import sha256
from pathlib import Path

LAB = Path(__file__).resolve().parents[2] / "lab06"
sys.path.insert(0, str(LAB))
import run  # noqa: E402


def replay(dest):
    archive = dest.parent / "archive"
    archive.mkdir(mode=0o700)
    execute = run.execute

    def observe(work, tool, *args):
        report = execute(work, tool, *args)
        if tool == "fbx" and args == ("export", "FX02"):
            for name in ("model.fbx", "texture.png"):
                (archive / name).write_bytes((work / name).read_bytes())
        return report

    run.execute = observe
    try:
        run.main()
    finally:
        run.execute = execute
    case = json.loads((dest / "fbx-FX02.json").read_bytes())
    for name, item in case["inputs"].items():
        if sha256((archive / name).read_bytes()).hexdigest() != item["sha256"]:
            raise ValueError("Captured fixture differs from runner input")


if __name__ == "__main__":
    replay(Path(sys.argv[1]))
