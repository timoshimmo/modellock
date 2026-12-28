"""Separate read-only observation of the same synthetic FBX under Blender."""

from pathlib import Path
import json
import sys
import shutil
import tempfile
from assurance import digest, signature, manifest
from adapters import build

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "lab06"))
import run  # noqa: E402


def read(folder, base, mode):
    ref = manifest(base)
    expected = {
        "model.fbx": ref["source"],
        "texture.png": base["scene"]["assets"][0]["sha256"],
    }
    with (
        tempfile.TemporaryDirectory() as stage,
        tempfile.TemporaryDirectory() as scratch,
    ):
        scripts, work = Path(stage), Path(scratch)
        for name, key in expected.items():
            shutil.copyfile(folder / name, work / name)
            (work / name).chmod(0o400)
            if signature(work / name) != key:
                raise ValueError("source mismatch")
        old = run.ROOT
        try:
            shutil.copy(old / "worker.py", scripts)
            shutil.copy(HERE / "evaluated.py", scripts / "fbx.py")
            run.ROOT = scripts
            report = run.execute(work, "fbx", mode, *expected.values())
        finally:
            run.ROOT = old
        if any(signature(work / k) != v for k, v in expected.items()):
            raise ValueError("source drift")
        return report


def evaluate(folder):
    base = json.loads(build(json.loads((folder / "fbx.json").read_bytes()), "fbx"))
    scene = base["scene"]
    meshes = {m["id"]: m for m in scene["meshes"]}
    subjects = {o["sourceId"]: o for o in scene["objects"]}
    cases = {}
    for mode in ["plain", "finish", "bevel"]:
        capture = read(folder, base, mode)
        items = capture["items"]
        if items.keys() != subjects.keys():
            raise ValueError("incomplete observation")
        if mode == "plain":
            original = items
        differences = {}
        for k, o in subjects.items():
            seen = items[k]
            ref = {"world": o["world"]}
            if o["mesh"]:
                m = meshes[o["mesh"]]
                ref.update(
                    vertices=m["vertices"],
                    faces=m["faces"],
                    slots=o["faceSlots"],
                    colors=original[k]["colors"],
                )
            if o["kind"] == "CAMERA":
                c = next(c for c in scene["cameras"] if c["objectId"] == o["id"])
                ref["camera"] = {key: c[key] for key in seen["camera"]}
            if ref.keys() != seen.keys():
                raise ValueError("incomplete fields")
            diff = sorted(field for field in ref if ref[field] != seen[field])
            if diff:
                differences[k] = diff
        target = items["R07-UnitA"]
        cases[mode] = dict(
            blender=capture["app"],
            hash=digest(capture),
            objects=len(items),
            differences=differences,
            vertices=len(target["vertices"]),
            faces=len(target["faces"]),
            tint=target["colors"][0],
        )
    return dict(
        source=base["source"]["sha256"],
        baseline=base["baseline"]["id"],
        cases=cases,
        finalRender="NOT_RUN",
    )


if __name__ == "__main__":
    print(json.dumps(evaluate(Path(sys.argv[1])), indent=2))
