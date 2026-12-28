"""Repeat the real synthetic IFC workers and challenge the resulting manifest."""

import json
import shutil
import sys
import tempfile
from pathlib import Path
from hashlib import sha256

from oracle import ROOT, MANIFEST, AUTHOR, challenge, oracle

LAB = ROOT / "harness"
sys.path[:0] = [str(LAB / "lab06"), str(LAB / "lab08")]
import run  # noqa: E402
from assurance import manifest  # noqa: E402
from adapters import build  # noqa: E402


def replay():
    original = run.ROOT
    with tempfile.TemporaryDirectory() as scratch:
        folder = Path(scratch)
        for path in original.glob("*.py"):
            shutil.copy(path, folder / path.name)
        shutil.copy(original / "ifc.py", folder / "base_ifc.py")
        shutil.copy(LAB / "lab07/observe_ifc.py", folder / "ifc.py")
        run.ROOT = folder
        try:
            with tempfile.TemporaryDirectory() as work:
                run.execute(Path(work), "probe")
            raw = run.run_case("ifc", "FX02")
        finally:
            run.ROOT = original
    fresh = manifest(json.loads(build(raw, "ifc")))
    committed = json.loads(MANIFEST.read_bytes())
    if fresh != committed:
        raise ValueError("Regenerated manifest differs from archived evidence")
    return dict(
        scope="E09-07 synthetic IFC4 FX02 only",
        source=fresh["source"],
        baseline=fresh["baseline"],
        archivedManifestSHA256=sha256(MANIFEST.read_bytes()).hexdigest(),
        freshManifestMatchesArchived=True,
        inventory={k: dict(stepEntity=AUTHOR[k][0], **v) for k, v in oracle().items()},
        challenges=challenge(fresh),
    )


if __name__ == "__main__":
    print(json.dumps(replay(), indent=2, allow_nan=False))
