"""Record private trials and check the generated results against a frozen reference."""

from pathlib import Path
import hashlib
import json
import sys

HERE = Path(__file__).resolve().parent
CASES = ("FX01", "FX02")
OUTPUTS = (
    "model.blend",
    "model.fbx",
    "model.ifc",
    "native.ifc",
    "ids.json",
    "source.json",
    "fbx.json",
    "ifc.json",
    "native.json",
)


def inventory(directory):
    results = {}
    for case in CASES:
        root = directory / case
        files = {}
        for name in OUTPUTS:
            data = (root / name).read_bytes()
            if not data:
                raise ValueError(name)
            files[name] = dict(bytes=len(data), sha256=hashlib.sha256(data).hexdigest())
        meta = json.loads((root / "ids.json").read_text())
        ids = meta.pop("ids")
        if (
            meta != dict(blender="5.1.0", schema="IFC4", writer="0.8.5")
            or set(ids) != {"Deck", "Screen"}
            or len(set(ids.values())) != 2
        ):
            raise ValueError("native author identity")
        results[case] = dict(files=files, native_ids=ids)
    return results


def compare(actual, reference):
    for case in CASES:
        for name in ("source.json", "fbx.json", "ifc.json", "native.json", "model.ifc"):
            if actual[case]["files"][name] != reference[case]["files"][name]:
                raise ValueError(f"drift in {case} {name}")


if __name__ == "__main__":
    result = inventory(Path(sys.argv[1]))
    compare(result, json.loads((HERE / "runs.json").read_text())[0])
    print(json.dumps(result, sort_keys=True, indent=2))
