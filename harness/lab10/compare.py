"""Compare private original and repeated RGB samples after checking both EXR hashes."""

from hashlib import sha256
import json
from pathlib import Path
import sys

import numpy as np
import OpenEXR


def load(folder, row):
    path = folder / row["id"] / "raw.exr"
    if sha256(path.read_bytes()).hexdigest() != row["output"]:
        raise ValueError("EXR digest differs from run")
    return OpenEXR.File(str(path))


def compare(old, new):
    root = Path(__file__).resolve().parents[2]
    refs = root / "docs/stage-0/rendering/runs.jsonl"
    originals = {r["id"]: r for r in map(json.loads, refs.read_text().splitlines())}
    for row in json.loads(Path(__file__).with_name("replay.json").read_text()):
        a, b = load(old, originals[row["id"]]), load(new, row)
        delta = np.abs(
            a.channels()["RGB"].pixels.astype(float) - b.channels()["RGB"].pixels
        )
        if not np.isfinite(delta).all():
            raise ValueError("nonfinite comparison")
        yield dict(
            id=row["id"],
            changedChannels=int(np.count_nonzero(delta)),
            maxAbsolute=float(delta.max()),
            differingHeaderStrings=sorted(
                k
                for k in a.header().keys() | b.header().keys()
                if str(a.header().get(k)) != str(b.header().get(k))
            ),
        )


if __name__ == "__main__":
    print(json.dumps(list(compare(*map(Path, sys.argv[1:]))), indent=2))
