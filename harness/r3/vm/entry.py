"""Guest preflight before loading the pinned model."""

import ctypes
import errno
import os
from pathlib import Path
import runpy
import sys

if os.getuid() == 2002:
    sys.path.append("/usr/lib/python3/dist-packages")
import socket

lib = ctypes.CDLL("libseccomp.so.2")
lib.seccomp_init.restype = ctypes.c_void_p
ctx = ctypes.c_void_p(lib.seccomp_init(0x7FFF0000))
if not ctx or lib.seccomp_attr_set(ctx, 4, 1):
    raise RuntimeError("filter")
for call in (
    b"socket",
    b"connect",
    b"ptrace",
    b"mount",
    b"unshare",
    b"setns",
    b"io_uring_setup",
    b"process_vm_writev",
    b"execve",
    b"execveat",
):
    nr = lib.seccomp_syscall_resolve_name(call)
    if nr < 0 or lib.seccomp_rule_add(ctx, 0x50000 | errno.EPERM, nr, 0):
        raise RuntimeError("rule")
if lib.seccomp_load(ctx):
    raise RuntimeError("load")
if os.getuid() not in (2001, 2002) or os.listdir("/sys/class/net") != ["lo"]:
    raise RuntimeError("identity or interfaces")
model = "model.ifc" if os.getuid() == 2001 else "model.fbx"
for operation in (
    lambda: Path("/private/sibling").read_bytes(),
    lambda: os.open("/private/sibling", os.O_WRONLY),
    lambda: os.open(model, os.O_WRONLY),
    lambda: socket.socket(),
):
    try:
        operation()
    except PermissionError:
        continue
    raise RuntimeError("access allowed")
print(
    "R3_BOUNDARY",
    os.getuid(),
    "guard-read guard-write input-write socket denied",
    flush=True,
)
runpy.run_path("/importer.py", run_name="__main__")
