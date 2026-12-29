# R3 · Local virtual machine importer trial

**Synthetic use only. Independent validation pending.** One complete Blender FBX import and one IfcOpenShell IFC tessellation run in separate QEMU software-emulated Linux guests per pair. Both subjects are the fixed R1 FX02 controls. A second pair starts with fresh memory. [Guest records](evidence.json) include serial output, local elapsed seconds relative to the paired trial, build digests and byte comparison with the [native references](../importers/README.md). Do not use these timings for capacity planning.

## Boundary

- Only a trusted local build directory, installed Debian packages and the locked Lab 06 dependencies may be used. [Staging](stage.py) rejects changed inputs before copying. Each newc initramfs includes one pinned model, the FBX texture where applicable, runtime libraries, the importer and the supervisor. No repository mount, host directory share, network adapter, guest agent, monitor or persistent writable disk. Images contain private fixtures and third-party software. Keep them private.
- [Guest init](init) creates a 64 MiB temporary filesystem and a separate 1 MiB sticky job directory. A root-owned input is copied before dropping privilege. The [launcher](launch.c) clears supplementary groups and the environment, sets no-new-privileges and uses guest UID/GID 2001 or 2002. Per-process limits include 180 CPU seconds, 6 GiB virtual address space, 1 MiB per file and 256 descriptors. Guest RAM is 2,560 MiB with one virtual CPU. These are not host-wide resource limits.
- [Entry](entry.py) requires loopback only and applies a synchronized syscall denylist before import. Checks require denied sibling reads and writes, input writes and socket creation. The guest supervisor checks the sentinel and input bytes after import. The host caps serial output at 16 KiB, rejects incomplete checks, duplicate output, missing shutdown and any result of 4 KiB or larger. Native reference bytes must match exactly. Any failure invalidates that trial. No substitute importer or automatic retry.
- [Host trial](trial.py) applies a 300-second deadline per guest and terminates its process group on errors. The [parent guard](guard.py) requests kernel termination when the directly supervising thread exits. [Controller-loss evidence](cleanup.json) records a separate interrupted IFC boot. The test observer registers as a child subreaper, watches the QEMU process descriptor and confirms termination by SIGKILL and collection of its exit status. This covers one local failure mode only.

The guest is an observable lab boundary. Its console messages do not provide independent attestation. The tests do not cover hostile models, arbitrary archives, production scanner update trust, compromised images, independent host quotas, host power loss, external storage, physical erasure or distributed cleanup. The full importer uses a denylist inside a guest, unlike the limited R2 memory-only allowlist. R1 and R2 remain historical controls. No external intake is enabled.

## Reproduction on a trusted lab host

Use x86-64 Debian 13, Python 3.12.14, Blender 4.3.2+dfsg-2, Python 3.13, NumPy 2.2.4 for Blender, GCC with static libc, libseccomp2, locked [wheels](../../lab06/requirements.txt), and the R1 private synthetic files with the exact hashes in stage.py. The build copies a Python distribution and resolved native libraries. Run only against reviewed installed software. Keep the private scratch root separate from source and dependency paths.

[Package hashes](packages.sha256) identify the Debian trixie downloads for this run. Use a trusted signed Debian package index to acquire matching packages in a private staging directory. Verify the list before extracting with dpkg-deb. The kernel, firmware and QEMU are loaded from the extracted tree. The recorded image hashes identify this run only. Timestamps, filesystem metadata and native builds can differ across image builds.

```sh
set -euo pipefail
umask 077
vm=$PWD/harness/r3/vm
export R3_WORK=$(mktemp -d)
export R3_TOOLS=/tmp/vm3/tools
export ML06_DEPS=/tmp/ml07deps
export R3_INPUT=/tmp/r1source
(cd /tmp/vm3 && sha256sum -c "$vm/packages.sha256")
for kind in ifc fbx; do
    bash "$vm/build.sh" "$kind"
    bash "$vm/image.sh" "$kind"
done
python -B "$vm/orphan.py" > "$R3_WORK/cleanup.json"
python -B "$vm/trial.py" > "$R3_WORK/evidence.json"
```

Run as an unprivileged user. Never run the guest init or launcher directly on a host. Review the evidence before retention or disposal. A new export or changed native reference needs its own review. No guest image, package, raw model or private render is included in Git.
