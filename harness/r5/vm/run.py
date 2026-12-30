"""Local only. Requires fresh R3 image trees and the private R4 B originals."""

from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from hashlib import sha256
import json
import os
import sys
import time
from harness.r3.vm import trial

HERE = Path(__file__).resolve().parent
R4 = HERE.parents[1] / "r4"
PIN = json.loads((R4 / "runs.json").read_text())[1]["FX02"]


def expected(kind):
    if kind == "ifc":
        name = "native.ifc"
        data = []
        for o in json.loads((R4 / "FX02/source.json").read_text())["objects"]:
            triangles = []
            for face in o["faces"]:
                points = [o["vertices"][j] for j in face]
                i = points.index(min(points))
                triangles.append(points[i:] + points[:i])
            data.append(
                [
                    o["name"],
                    PIN["native_ids"][o["name"]],
                    "IfcBuildingElementProxy",
                    sorted(triangles),
                ]
            )
        data.sort()
        build = "0.8.4"
    else:
        name = "model.fbx"
        r = json.loads((R4 / "FX02/fbx.json").read_text())
        data = [r["observed"], r["observed_views"], r["observed_materials"]]
        build = "4.3.2"
    return json.dumps(
        dict(
            source=PIN["files"][name]["sha256"],
            projection=sha256(json.dumps(data, sort_keys=True).encode()).hexdigest(),
            build=build,
        ),
        sort_keys=True,
    ).encode()


def stage(kind):
    root = Path(os.environ["R3_WORK"]) / kind
    name = {"ifc": "native.ifc", "fbx": "model.fbx"}[kind]
    p = Path(os.environ["R5_SOURCE"]) / name
    info = PIN["files"][name]
    if p.is_symlink() or not p.is_file() or p.stat().st_size != info["bytes"]:
        raise ValueError("type or size")
    data = p.read_bytes()
    if sha256(data).hexdigest() != info["sha256"]:
        raise ValueError("digest")
    (root / "inputs").mkdir()
    (root / "inputs" / ("model." + kind)).write_bytes(data)
    (root / "pin").write_text(info["sha256"])


def main():
    work = Path(os.environ["R3_WORK"]).resolve()
    tools = Path(os.environ["R3_TOOLS"]).resolve()
    env = dict(
        PATH="/usr/bin:/bin",
        HOME=str(work),
        R3_WORK=str(work),
        R3_TOOLS=str(tools),
        LC_ALL="C",
    )
    files = [
        work / "ifc.img",
        work / "fbx.img",
        tools / "usr/bin/qemu-system-x86_64",
        tools / "usr/share/seabios/bios-256k.bin",
        tools / "usr/share/qemu/linuxboot_dma.bin",
        *list((tools / "boot").glob("vmlinuz-*")),
    ]

    def hashes():
        return {p.name: trial.checksum(p) for p in files}

    pins = hashes()
    start = time.monotonic()

    def run(kind):
        begin = time.monotonic() - start
        raw = trial.execute(
            [sys.executable, "-IS", trial.HERE / "guard.py", str(os.getpid()), kind],
            env,
        )
        (work / (kind + ".log")).write_bytes(raw)
        return dict(
            kind=kind,
            begin=begin,
            end=time.monotonic() - start,
            serial=raw.decode("ascii"),
            **trial.validate(kind, raw),
        )

    trial.expected = expected
    with ThreadPoolExecutor(max_workers=2) as pool:
        runs = list(pool.map(run, trial.UID))
    if pins != hashes() or max(r["begin"] for r in runs) >= min(r["end"] for r in runs):
        raise ValueError("image or overlap")
    print(
        json.dumps(
            dict(host="local TCG", independent=False, sha256=pins, runs=runs), indent=2
        )
    )


if __name__ == "__main__":
    if len(sys.argv) == 2:
        stage(sys.argv[1])
    else:
        main()
