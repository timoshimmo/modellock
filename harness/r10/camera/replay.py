"""Private generated trial with observation comparison and variable file receipts."""

from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
LAB = HERE.parents[1]


def run():
    if (
        sha256((LAB / "r7/fbx/job.py").read_bytes()).hexdigest()
        != "acd8a3574ebac4dce8076078bdab08b1d42cfc9ccb093d4cc8ff626b49e1ac62"
    ):
        raise ValueError("R7 adapter drift")
    with TemporaryDirectory() as d:
        root = Path(d) / "room"
        root.mkdir(mode=0o700)
        subprocess.run(
            [
                sys.executable,
                "-IS",
                LAB / "lab06/worker.py",
                "/usr/bin/blender",
                "-b",
                "--factory-startup",
                "--disable-autoexec",
                "-t",
                "1",
                "--python-exit-code",
                "1",
                "-P",
                HERE / "worker.py",
            ],
            env=dict(HOME=d, TMPDIR=d, PATH="/usr/bin:/bin", OPENBLAS_NUM_THREADS="1"),
            stdout=sys.stderr,
            cwd=root,
            check=True,
            timeout=100,
        )
        data = json.loads((root / "observations.json").read_bytes())
        receipts = {}
        for case in ("control", "shift", "crop"):
            for ext in ("blend", "fbx"):
                name = f"{case}.{ext}"
                raw = (root / name).read_bytes()
                if not raw:
                    raise ValueError(name)
                receipts[name] = dict(sha256=sha256(raw).hexdigest(), bytes=len(raw))
    return data, receipts


PINS = {
    "control": "76e3b8fcf983edf1a24f93c09f6405a30b42fa6f297bc909a1cd3f7012c43aae",
    "crop": "3cb0439f7b1445be23a4fb475a2a13c30db7b6b3e2ec6abecda86d5f378e0c88",
    "shift": "132b905bb24c67b42687d2395cc781aafbe7e0b883852d834248dee040ee395f",
}
FRAMING = {"fit", "resolution", "percent", "pixel_aspect", "region", "border", "crop"}


def encode(value):
    return json.dumps(value, sort_keys=True, allow_nan=False)


def compare(case, source, observed):
    if (
        sha256(encode(source).encode()).hexdigest() != PINS[case]
        or observed.keys() != source.keys()
    ):
        raise ValueError("source drift or incomplete fields")
    changed = sorted(k for k, v in source.items() if encode(v) != encode(observed[k]))
    if observed["type"] != "PERSP":
        raise ValueError("unsupported projection")
    p = observed["projection"]
    if (
        len(p) != 4
        or any(len(row) != 4 or any(type(v) is not float for v in row) for row in p)
        or p[3] != [0.0, 0.0, -1.0, 0.0]
    ):
        raise ValueError("invalid perspective matrix")
    axis = [(1 - p[0][2]) / 2, (1 + p[1][2]) / 2]
    return dict(changed=changed, axis_full_frame_xy=axis, delivery="BLOCKED")


def summarize(data):
    if data.keys() != PINS.keys():
        raise ValueError("incomplete experiment")
    result = {}
    for case, row in data.items():
        source = row["source"]
        expected = row["imported"] | {k: source[k] for k in FRAMING}
        for k, v in expected.items():
            if k != "projection" and encode(v) != encode(row["staged"][k]):
                raise ValueError("unexpected staging side effect")
        result[case] = {
            key: compare(case, source, observed) for key, observed in row.items()
        }
    return dict(delivery="BLOCKED", cases=data, measurements=result)


if __name__ == "__main__":
    data, _ = run()
    print(json.dumps(summarize(data), sort_keys=True, allow_nan=False, indent=2))
