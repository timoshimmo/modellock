"""Abort a disposable lab controller during guest boot. Never target existing jobs."""

import ctypes
import signal
import json
import os
from pathlib import Path
import selectors
import subprocess
import sys
import time

HERE = Path(__file__).resolve().parent


def controller():
    proc = subprocess.Popen(
        [sys.executable, "-IS", HERE / "guard.py", str(os.getpid()), "ifc"],
        stdin=subprocess.DEVNULL,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    try:
        for _ in range(100):
            if proc.poll() is not None:
                raise RuntimeError("guest startup failed")
            if Path(f"/proc/{proc.pid}/exe").resolve().name == "qemu-system-x86_64":
                time.sleep(0.5)
                print(proc.pid, flush=True)
                if sys.stdin.readline() == "abort\n":
                    os._exit(73)
                raise RuntimeError("no abort")
            time.sleep(0.05)
        raise RuntimeError("no QEMU")
    finally:
        proc.kill()
        proc.wait()


def observe():
    if ctypes.CDLL(None).prctl(36, 1, 0, 0, 0):  # PR_SET_CHILD_SUBREAPER
        raise RuntimeError("subreaper unavailable")
    env = {k: os.environ[k] for k in ["R3_TOOLS", "R3_WORK"]}
    env.update(PATH="/usr/bin:/bin", HOME=env["R3_WORK"], LC_ALL="C")
    with subprocess.Popen(
        [sys.executable, "-IS", __file__, "controller"],
        env=env,
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        text=True,
    ) as proc:
        guest = int(proc.stdout.readline())
        fd = os.pidfd_open(guest)
        try:
            with selectors.DefaultSelector() as poll:
                poll.register(fd, selectors.EVENT_READ)
                if poll.select(0):
                    raise RuntimeError("premature exit")
                print("abort", file=proc.stdin, flush=True)
                if proc.wait(timeout=5) != 73 or not poll.select(5):
                    raise RuntimeError("cleanup failed")
                _, status = os.waitpid(guest, 0)
                if os.waitstatus_to_exitcode(status) != -signal.SIGKILL:
                    raise RuntimeError("unexpected guest termination")
        finally:
            os.close(fd)
    print(
        json.dumps(
            dict(
                controllerExit=73,
                guest="ifc",
                phase="boot",
                pidfdExitWithinSeconds=5,
                reaped=True,
                delivery="BLOCKED",
            )
        )
    )


if __name__ == "__main__":
    if len(sys.argv) == 2:
        controller()
    else:
        observe()
