"""Launch one disposable QEMU process per synthetic import, without shared mounts."""

import base64
from concurrent.futures import ThreadPoolExecutor
from hashlib import file_digest, sha256
import json
import os
from pathlib import Path
import selectors
import signal
import subprocess
import sys
import time

HERE = Path(__file__).resolve().parent
UID = {"ifc": 2001, "fbx": 2002}
LIMIT = 16384


def checksum(path):
    with path.open("rb") as f:
        return file_digest(f, "sha256").hexdigest()


def expected(kind):
    return (HERE.parent / "importers" / f"expected-{kind}.json").read_bytes()


def validate(kind, raw):
    if len(raw) > LIMIT:
        raise ValueError("serial limit")
    uid = UID[kind]
    lines = raw.decode("ascii").splitlines()
    if lines[:3] != [
        f"R3_BOOT {uid}",
        "R3_CHECKS",
        f"R3_BOUNDARY {uid} guard-read guard-write input-write socket denied",
    ]:
        raise ValueError("missing containment checks")
    if (
        len(lines) != 5
        or not lines[4].endswith("reboot: Power down")
        or not lines[3].startswith("R3_RESULT ")
    ):
        raise ValueError("incomplete shutdown")
    report = base64.b64decode(lines[3][10:], validate=True)
    if len(report) >= 4096 or report != expected(kind):
        raise ValueError("guest output differs from pinned native reference")
    return {
        "uid": uid,
        "checks": lines[2],
        "bytes": len(report),
        "digest": sha256(report).hexdigest(),
        "delivery": "BLOCKED",
    }


def execute(command, env, seconds=300):
    deadline = time.monotonic() + seconds
    output = bytearray()
    with subprocess.Popen(
        command,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        stdin=subprocess.DEVNULL,
        cwd=env["R3_WORK"],
        env=env,
        start_new_session=True,
    ) as proc:
        try:
            with selectors.DefaultSelector() as poll:
                poll.register(proc.stdout, selectors.EVENT_READ)
                while True:
                    left = deadline - time.monotonic()
                    if left <= 0 or not poll.select(left):
                        raise TimeoutError("guest deadline")
                    chunk = os.read(proc.stdout.fileno(), LIMIT + 1 - len(output))
                    if not chunk:
                        break
                    output.extend(chunk)
                    if len(output) > LIMIT:
                        raise ValueError("serial limit")
            if proc.wait(timeout=max(0, deadline - time.monotonic())) != 0:
                raise RuntimeError("guest failed")
        finally:
            if proc.poll() is None:
                os.killpg(proc.pid, signal.SIGKILL)
                proc.wait(timeout=5)
    return bytes(output)


def main():
    work = Path(os.environ["R3_WORK"]).resolve(strict=True)
    tools = Path(os.environ["R3_TOOLS"]).resolve(strict=True)
    env = dict(
        PATH="/usr/bin:/bin",
        HOME=str(work),
        R3_WORK=str(work),
        R3_TOOLS=str(tools),
        LC_ALL="C",
    )
    (kernel,) = (tools / "boot").glob("vmlinuz-*-cloud-amd64")
    files = [
        kernel,
        tools / "usr/bin/qemu-system-x86_64",
        tools / "usr/share/seabios/bios-256k.bin",
        tools / "usr/share/qemu/linuxboot_dma.bin",
        *(work / f"{k}.img" for k in UID),
    ]
    pins = {p.name: checksum(p) for p in files}
    start = time.monotonic()

    def run(kind):
        begin = time.monotonic() - start
        raw = execute(
            [sys.executable, "-IS", HERE / "guard.py", str(os.getpid()), kind], env
        )
        end = time.monotonic() - start
        return dict(
            kind=kind,
            begin=begin,
            end=end,
            serial=raw.decode("ascii"),
            **validate(kind, raw),
        )

    runs = []
    with ThreadPoolExecutor(max_workers=2) as pool:
        for _ in range(2):
            pair = list(pool.map(run, UID))
            if max(r["begin"] for r in pair) >= min(r["end"] for r in pair):
                raise RuntimeError("no overlap")
            runs.extend(pair)
    if pins != {p.name: checksum(p) for p in files}:
        raise RuntimeError("image drift")
    print(
        json.dumps(
            dict(host="local TCG", independent=False, sha256=pins, runs=runs), indent=2
        )
    )


if __name__ == "__main__":
    main()
