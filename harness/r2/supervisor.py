"""R2 restricted projections. Only previously recorded, synthetic FX02 digests."""

from hashlib import sha256
import json
import os
from pathlib import Path
import selectors
import signal
import stat
import subprocess
import sys
import tempfile
import time

HERE = Path(__file__).resolve().parent
R1 = HERE.parent / "remediation"
PINS = {
    "ifc": json.loads((R1 / "ifc/evidence.json").read_bytes())["source"],
    "fbx": json.loads((R1 / "bridge/results.json").read_bytes())[0]["request"]["files"][
        "model.fbx"
    ],
}
CONTROLS = {
    "probe": b"control",
    "timeout": b"timeout",
    "overflow": b"overflow",
    "marker": b"R2_INERT_BLOCK",
}
MAX_IN = 65536
MAX_OUT = 8192


def admit(mode, data):
    if not 0 < len(data) <= MAX_IN:
        raise ValueError("size")
    if mode in PINS:
        if sha256(data).hexdigest() != PINS[mode]:
            raise ValueError("unregistered generation")
    elif data != CONTROLS.get(mode):
        raise ValueError("not a control")


def read_pinned(folder, mode):
    if mode not in PINS:
        raise ValueError("not a fixture")
    directory = os.open(folder, os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        fd = os.open(
            f"model.{mode}",
            os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK,
            dir_fd=directory,
        )
        with os.fdopen(fd, "rb") as stream:
            info = os.fstat(fd)
            if (
                not stat.S_ISREG(info.st_mode)
                or info.st_nlink != 1
                or not 0 < info.st_size <= MAX_IN
            ):
                raise ValueError("not a bounded regular file")
            data = stream.read(MAX_IN + 1)
    finally:
        os.close(directory)
    admit(mode, data)
    return data


def validate_projection(mode, answer):
    # Freeze the allowed response from the first diagnostic capture.
    expected = json.loads((HERE / "isolation.json").read_bytes())["projections"][mode]
    if json.dumps(answer, sort_keys=True, allow_nan=False) != json.dumps(
        expected, sort_keys=True
    ):
        raise ValueError("unrecognized output")


def status(pid):
    return {
        k: v.strip()
        for k, v in (
            line.split(":", 1)
            for line in Path(f"/proc/{pid}/status").read_text().splitlines()
        )
    }


def witness(pid):
    s = status(pid)
    if (
        s["NoNewPrivs"] != "1"
        or s["Seccomp"] != "2"
        or int(s["CapEff"], 16)
        or s["Threads"] != "1"
        or int(s["Seccomp_filters"]) <= int(status("self")["Seccomp_filters"])
        or set(os.listdir(f"/proc/{pid}/fd")) != {"0", "1", "2"}
    ):
        raise RuntimeError("unconfirmed confinement")


def exchange(proc, mode, data, deadline):
    header = b"LOCKED\n"
    response = bytearray()
    with selectors.DefaultSelector() as poll:
        poll.register(proc.stdout, selectors.EVENT_READ)
        while len(response) < len(header):
            if not poll.select(max(0, deadline - time.monotonic())):
                raise TimeoutError("startup")
            part = os.read(proc.stdout.fileno(), len(header) - len(response))
            if not part:
                raise RuntimeError("worker failed before readiness")
            response.extend(part)
        if response != header:
            raise RuntimeError("invalid readiness")
        witness(proc.pid)
        response.clear()
        if mode == "timeout":
            deadline = min(deadline, time.monotonic() + 0.15)
        os.set_blocking(proc.stdin.fileno(), False)
        poll.register(proc.stdin, selectors.EVENT_WRITE)
        while True:
            if time.monotonic() >= deadline:
                raise TimeoutError("processing")
            for key, _ in poll.select(max(0, deadline - time.monotonic())):
                if key.fileobj is proc.stdin:
                    data = data[os.write(proc.stdin.fileno(), data) :]
                    if not data:
                        poll.unregister(proc.stdin)
                        proc.stdin.close()
                else:
                    chunk = os.read(proc.stdout.fileno(), MAX_OUT + 1 - len(response))
                    if not chunk:
                        if (
                            data
                            or proc.wait(timeout=max(0, deadline - time.monotonic()))
                            != 0
                        ):
                            raise RuntimeError("incomplete worker")
                        return json.loads(response)
                    response.extend(chunk)
                    if len(response) > MAX_OUT:
                        raise OverflowError("response")


def run(mode, data):
    admit(mode, data)
    with tempfile.TemporaryDirectory() as sandbox:
        root = Path(sandbox)
        sentinel = root / "sentinel"
        sentinel.write_bytes(os.urandom(32))
        sentinel.chmod(0o600)
        original = sentinel.read_bytes()
        work = root / "job"
        work.mkdir(mode=0o700)
        (work / "alias").symlink_to("../sentinel")
        env = dict(
            HOME=str(work),
            TMPDIR=str(work),
            PATH="/usr/bin:/bin",
            LC_ALL="C.UTF-8",
            OPENBLAS_NUM_THREADS="1",
            OMP_NUM_THREADS="1",
        )
        deps = Path(os.environ["ML06_DEPS"]).resolve(strict=True)
        command = [sys.executable, "-IBS", HERE / "worker.py", mode, deps]
        deadline = time.monotonic() + 15
        with subprocess.Popen(
            command,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            cwd=work,
            env=env,
            close_fds=True,
            start_new_session=True,
        ) as proc:
            try:
                answer = exchange(proc, mode, data, deadline)
            finally:
                if proc.poll() is None:
                    os.killpg(proc.pid, signal.SIGKILL)
                proc.wait(timeout=3)
                if sentinel.read_bytes() != original or set(work.iterdir()) != {
                    work / "alias"
                }:
                    raise RuntimeError("filesystem changed")
    if root.exists():
        raise RuntimeError("cleanup failed")
    if mode in PINS:
        validate_projection(mode, answer)
    return answer


def control(mode):
    return run(mode, CONTROLS[mode])


def campaign(folder):
    denials = control("probe")
    expected = {
        "readSibling",
        "writeSibling",
        "metadata",
        "readAlias",
        "create",
        "network",
        "localSocket",
    }
    if denials != {k: "DENIED" for k in expected} or control("marker") != "MARKER":
        raise RuntimeError("failed isolation preflight")
    for mode, error in [("overflow", OverflowError), ("timeout", TimeoutError)]:
        try:
            control(mode)
        except error as exc:
            if str(exc) != ("processing" if mode == "timeout" else "response"):
                raise
        else:
            raise RuntimeError("limit failed")
    results = {}
    for mode in PINS:
        data = read_pinned(folder, mode)
        first = run(mode, data)
        if first != run(mode, data) or first["sha256"] != PINS[mode]:
            raise RuntimeError("projection mismatch")
        results[mode] = first
    return dict(
        boundary=denials,
        marker="BLOCKED",
        timeout="STOPPED",
        overflow="STOPPED",
        clean=True,
        repeatPerFormat=2,
        projections=results,
        externalIntake="BLOCKED",
    )


if __name__ == "__main__":
    print(json.dumps(campaign(Path(sys.argv[1])), indent=2, sort_keys=True))
