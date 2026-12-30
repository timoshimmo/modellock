"""Keep original worker requests and readbacks with the synthetic film."""

import gzip
import json
import sys
from pathlib import Path
from harness.r13.controls import report as cycles
from harness.r13.native import run

HERE = Path(__file__).resolve().parent


def bundle(raw, probes, controls):
    folders = {f"tile/{i}": raw / str(i) for i in range(run.COUNT)}
    for i, (x, y) in enumerate(cycles.OFFSETS):
        folders[f"probe/{i}"] = probes / str(i)
        folders[f"cycles/{i}"] = controls / f"{x}-{y}"
    data = {
        name: {k: (folder / (k + ".json")).read_text() for k in ("job", "capture")}
        for name, folder in folders.items()
    }
    return gzip.compress(json.dumps(data, sort_keys=True).encode(), mtime=0)


def check():
    data = json.loads(gzip.decompress((HERE / "readbacks.json.gz").read_bytes()))
    report = run.base.read(HERE / "evidence.json")
    controls = run.base.read(cycles.HERE / "evidence.json")
    usage = run.base.read(HERE / "usage.json")
    for group, count in (("tile", run.COUNT), ("probe", 3), ("cycles", 3)):
        for i in range(count):
            entry = data.pop(f"{group}/{i}")
            job = json.loads(entry["job"])
            capture = json.loads(entry["capture"])
            if group == "tile":
                row = report["tiles"][i]
                hashes = usage["tiles"][i]["receipt"]
                for k in ("job", "capture"):
                    run.require(
                        hashes[k + ".json"] == run.base.digest(entry[k].encode())
                    )
                run.require(
                    hashes["worker.py"]
                    == run.base.digest(run.worker(run.ENGINE).encode())
                )
            else:
                x, y = cycles.OFFSETS[i]
                if group == "cycles":
                    row = controls["regions"][f"{x}-{y}"]
                    observed = cycles.verify(x, y, job, capture)
                    run.require(
                        row["job"] == run.key(job)
                        and run.key(row["capture"]) == run.key(observed)
                    )
                    continue
                row = report["probes"][f"{x}-{y}"]
            run.validate(i, job, capture, group == "probe")
            run.require(
                row["job"] == run.key(job)
                and row["capture"] == run.base.digest(entry["capture"].encode())
            )
    run.require(not data)


if __name__ == "__main__":
    if len(sys.argv) == 1:
        check()
    else:
        sys.stdout.buffer.write(bundle(*map(Path, sys.argv[1:])))
