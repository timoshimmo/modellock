"""Enforce limits before executing the offline renderer."""

import os
import sys
import ctypes
import resource

os.umask(0o077)
for field, cap in [
    (resource.RLIMIT_CORE, 0),
    (resource.RLIMIT_AS, 16 << 30),
    (resource.RLIMIT_CPU, 600),
    (resource.RLIMIT_FSIZE, 64 << 20),
    (resource.RLIMIT_NOFILE, 1024),
    (resource.RLIMIT_NPROC, 512),
]:
    resource.setrlimit(field, (cap, cap))
lib = ctypes.CDLL("libseccomp.so.2")
lib.seccomp_init.restype = ctypes.c_void_p
ctx = ctypes.c_void_p(lib.seccomp_init(0x7FFF0000))
if not ctx:
    raise RuntimeError("seccomp unavailable")
for name in [
    b"socket",
    b"connect",
    b"ptrace",
    b"io_uring_setup",
    b"mount",
    b"setns",
    b"unshare",
]:
    number = lib.seccomp_syscall_resolve_name(name)
    if number < 0 or lib.seccomp_rule_add(ctx, 0x50001, number, 0):
        raise RuntimeError("rule")
if lib.seccomp_load(ctx):
    raise RuntimeError("seccomp failed")
os.execv(sys.argv[1], sys.argv[1:])
