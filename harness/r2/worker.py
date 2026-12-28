"""One generated control per process. Load fixed code before reading any bytes."""

import ctypes
import errno
import json
import os
from pathlib import Path
import resource
import socket
import sys

# No path or network operations are needed once processing starts.
ALLOWED = (
    "read",
    "write",
    "close",
    "exit",
    "exit_group",
    "brk",
    "mmap",
    "munmap",
    "mprotect",
    "mremap",
    "madvise",
    "futex",
    "clock_gettime",
    "gettimeofday",
    "getpid",
    "gettid",
    "rt_sigaction",
    "rt_sigprocmask",
    "rt_sigreturn",
    "sigaltstack",
    "getrandom",
    "sched_yield",
    "restart_syscall",
)


def lock():
    for field, limit in [
        (resource.RLIMIT_CORE, 0),
        (resource.RLIMIT_AS, 1 << 30),
        (resource.RLIMIT_FSIZE, 0),
        (resource.RLIMIT_CPU, 8),
        (resource.RLIMIT_NPROC, 0),
    ]:
        resource.setrlimit(field, (limit, limit))
    sys.path[:0] = [str(Path(__file__).resolve().parent), sys.argv[2]]
    from supervisor import admit
    import parsers
    import yara

    scanner = yara.compile(
        source='rule R2_Inert { strings: $x = "R2_INERT_BLOCK" condition: $x }'
    )
    lib = ctypes.CDLL("libseccomp.so.2")
    lib.seccomp_init.restype = ctypes.c_void_p
    ctx = ctypes.c_void_p(lib.seccomp_init(0x50000 | errno.EPERM))
    if not ctx or lib.seccomp_attr_set(ctx, 4, 1) != 0:  # SCMP_FLTATR_CTL_TSYNC
        raise RuntimeError("seccomp initialization")
    for call in ALLOWED:
        nr = lib.seccomp_syscall_resolve_name(call.encode())
        if nr < 0 or lib.seccomp_rule_add(ctx, 0x7FFF0000, nr, 0):
            raise RuntimeError("seccomp policy")
    if len(os.listdir("/proc/self/task")) != 1:
        raise RuntimeError("unexpected threads")
    for fd in os.listdir("/proc/self/fd"):
        if int(fd) > 2:
            try:
                os.close(int(fd))
            except OSError as e:
                if e.errno != errno.EBADF:
                    raise
    resource.setrlimit(resource.RLIMIT_NOFILE, (3, 3))
    if lib.seccomp_load(ctx) != 0:
        raise RuntimeError("seccomp activation")
    lib.seccomp_release(ctx)
    return parsers, scanner, admit


def denials():
    results = {}
    for name, call in {
        "readSibling": lambda: os.open("../sentinel", os.O_RDONLY),
        "writeSibling": lambda: os.open("../sentinel", os.O_WRONLY),
        "metadata": lambda: os.stat("../sentinel"),
        "readAlias": lambda: os.open("alias", os.O_RDONLY),
        "create": lambda: os.open("output", os.O_WRONLY | os.O_CREAT),
        "network": lambda: socket.socket(socket.AF_INET, socket.SOCK_STREAM),
        "localSocket": lambda: socket.socket(socket.AF_UNIX, socket.SOCK_STREAM),
    }.items():
        try:
            call()
        except OSError as exc:
            if exc.errno == errno.EPERM:
                results[name] = "DENIED"
                continue
            raise
        raise RuntimeError("missing denial")
    return results


def main():
    mode = sys.argv[1]
    parsers, scanner, admit = lock()
    checks = denials()
    os.write(1, b"LOCKED\n")
    data = sys.stdin.buffer.read(65537)
    admit(mode, data)
    if scanner.match(data=data, timeout=1):
        result = "MARKER"
    elif mode == "probe":
        result = checks
    elif mode == "ifc":
        result = parsers.parse_ifc(data)
    elif mode == "fbx":
        result = parsers.parse_fbx(data)
    elif mode == "timeout":
        while True:
            pass
    elif mode == "overflow":
        os.write(1, b"x" * 8193)
        return
    else:
        raise ValueError("unsupported")
    os.write(1, json.dumps(result, allow_nan=False).encode())


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        os.write(1, b"ERROR " + type(exc).__name__.encode())
        os._exit(1)
    os._exit(0)
