"""Linux synthetic lab only. Limit the process before loading an adapter."""
import ctypes
import errno
import os
import resource
import sys


def restrict():
    for key, cap in [
        (resource.RLIMIT_CORE, 0), (resource.RLIMIT_CPU, 30),
        (resource.RLIMIT_AS, 6 << 30), (resource.RLIMIT_FSIZE, 8 << 20),
        (resource.RLIMIT_NOFILE, 256), (resource.RLIMIT_NPROC, 512),
    ]:
        resource.setrlimit(key, (cap, cap))
    os.umask(0o077)
    lib = ctypes.CDLL("libseccomp.so.2")
    lib.seccomp_init.restype = ctypes.c_void_p
    ctx = ctypes.c_void_p(lib.seccomp_init(0x7fff0000))  # SCMP_ACT_ALLOW
    if not ctx:
        raise RuntimeError("seccomp init")
    for name in (b"socket", b"socketpair", b"connect", b"ptrace", b"mount",
                 b"unshare", b"setns", b"io_uring_setup", b"process_vm_writev"):
        number = lib.seccomp_syscall_resolve_name(name)
        if number < 0 or lib.seccomp_rule_add(ctx, 0x50000 | errno.EPERM, number, 0):
            raise RuntimeError("seccomp rule")
    if lib.seccomp_load(ctx):
        raise RuntimeError("seccomp load")
    lib.seccomp_release(ctx)


if __name__ == "__main__":
    restrict()
    os.execv(sys.argv[1], sys.argv[1:])
