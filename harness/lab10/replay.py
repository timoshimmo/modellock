"""E09 bounded FX02 replay against the pinned lab09 evidence."""

import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "harness/lab09"))
from run import attempt, texture, job  # noqa: E402
from review import read  # noqa: E402
from verify_boxes import verify_job  # noqa: E402


def repeat(folder):
    old = ROOT / "docs/stage-0/rendering/runs.jsonl"
    folder.mkdir(mode=0o700)
    texture(folder / "texture.png")
    for line in old.read_text().splitlines():
        ref = json.loads(line)
        if ref["view"] != "FX02" or ref["seed"] != 101:
            continue
        args = [ref[k] for k in ("view", "profile", "seed", "engine")]
        row = attempt(folder, *args)
        path = folder / row["id"]
        if row["exit"]:
            raise RuntimeError(row)
        data = job(*args[:3])
        read(path / "raw.exr", data["width"], data["height"])
        result = json.loads((path / "result.json").read_text())
        row["geometryAudit"] = verify_job(data, result, args[-1])
        row["changed"] = [
            k
            for k in ("job", "texture", "adapter", "version", "geometryAudit", "output")
            if row[k] != ref[k]
        ]
        yield row


if __name__ == "__main__":
    print(
        json.dumps(list(repeat(Path(sys.argv[1]).resolve())), indent=2, allow_nan=False)
    )
