"""Extend the controlled lab06 workers with read-only observation hooks."""

from pathlib import Path
import sys
import tempfile
import shutil

LAB = Path(__file__).resolve().parents[1] / "lab06"
sys.path.insert(0, str(LAB))
import run  # noqa: E402

with tempfile.TemporaryDirectory() as scratch:
    root = Path(scratch)
    for src in LAB.glob("*.py"):
        shutil.copy(src, root / src.name)
    for tool in ("fbx", "ifc"):
        shutil.copy(LAB / (tool + ".py"), root / ("base_" + tool + ".py"))
        shutil.copy(
            Path(__file__).with_name("observe_" + tool + ".py"), root / (tool + ".py")
        )
    run.ROOT = root
    if len(sys.argv) == 3 and sys.argv[2] == "--paired":
        import json

        (root / "paired").touch()
        with tempfile.TemporaryDirectory() as work:
            run.execute(Path(work), "probe")
        report = run.run_case("fbx", "FX01")
        with Path(sys.argv[1]).open("x") as f:
            json.dump(report, f)
    else:
        run.main()
