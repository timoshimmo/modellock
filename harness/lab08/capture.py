"""Run only the lab07 synthetic workers, keeping input bytes in private scratch."""

from pathlib import Path
import sys
import tempfile
import shutil
import json
from hashlib import sha256

HERE = Path(__file__).resolve().parent
LAB = HERE.parent / "lab06"
sys.path.insert(0, str(LAB))
import run  # noqa: E402


def capture(dest):
    dest.mkdir(mode=0o700)
    original = run.execute
    old_root = run.ROOT

    def collect(work, tool, *args):
        result = original(work, tool, *args)
        if args and args[0] == "export":
            for name in ("model." + tool, "texture.png"):
                if (work / name).exists():
                    with (dest / name).open("xb") as f:
                        f.write((work / name).read_bytes())
        return result

    with tempfile.TemporaryDirectory() as folder:
        root = Path(folder)
        for src in LAB.glob("*.py"):
            shutil.copy(src, root / src.name)
        for tool in ("ifc", "fbx"):
            shutil.copy(LAB / (tool + ".py"), root / ("base_" + tool + ".py"))
            shutil.copy(
                HERE.parent / "lab07" / ("observe_" + tool + ".py"),
                root / (tool + ".py"),
            )
        try:
            run.ROOT = root
            run.execute = collect
            with tempfile.TemporaryDirectory() as work:
                run.execute(Path(work), "probe")
            for tool in ("ifc", "fbx"):
                report = run.run_case(tool, "FX02")
                for name, item in report["inputs"].items():
                    if sha256((dest / name).read_bytes()).hexdigest() != item["sha256"]:
                        raise ValueError("archive mismatch")
                (dest / (tool + ".json")).write_text(
                    json.dumps(report, allow_nan=False)
                )
        finally:
            run.ROOT = old_root
            run.execute = original


if __name__ == "__main__":
    capture(Path(sys.argv[1]))
