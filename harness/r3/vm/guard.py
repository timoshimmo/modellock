"""Linux direct-parent death guard. Run in the child, before exec, never in preexec_fn."""

import ctypes
import os
from pathlib import Path
import signal
import sys


def main():
    expected = int(sys.argv[1])
    libc = ctypes.CDLL(None, use_errno=True)
    if libc.prctl(1, signal.SIGKILL, 0, 0, 0) or os.getppid() != expected:
        raise RuntimeError("parent lost")
    os.execv(
        "/bin/bash", ["bash", str(Path(__file__).with_name("boot.sh")), sys.argv[2]]
    )


if __name__ == "__main__":
    main()
