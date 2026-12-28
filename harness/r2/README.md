# R2 · Bounded inspection of generated FX02

**Only two known synthetic inputs. No customer or external processing.** This separate Linux experiment addresses the [R1 sibling access failure](../remediation/isolation/README.md) for a narrow inspection step. Earlier checksummed importers and renderers remain synthetic-only. No service, public upload path or automated fallback is present.

## Boundary

1. The [supervisor](supervisor.py) selects fixed filenames in an operator-controlled private directory. It rejects links, nonregular inputs, excess bytes and SHA-256 values outside the recorded R1 pair. The accepted input stays in memory. Only the fixed lab controls can run without the two source files.
2. A fresh isolated-mode Python process preloads trusted code, the locked dependencies and a YARA marker rule. It inherits a small explicit environment and only standard descriptors. No fixture is sent during bootstrap. The [worker](worker.py) caps CPU at eight seconds, address space at 1 GiB, file size and core dumps at zero and open descriptors at three. It requires one thread. A synchronized seccomp allowlist defaults to EPERM. It permits memory, time, signal, synchronization and basic descriptor operations. File opening, child creation, execution of new programs and networking are outside the list.
3. The worker tests file and socket denials before signalling readiness. The parent checks the handshake, thread count, zero effective capabilities, no-new-privileges, an increased kernel filter count and descriptor set via procfs. A control process sending the same handshake without the extra filter received zero bytes. The kernel filter count alone cannot authenticate policy content. Trusted worker code, interpreter, wheels, kernel and supervisor are assumptions.
4. The worker checks the pin again and scans before [scalar inspection](parser-notes.md). Input is limited to 64 KiB, output to 8 KiB, retries to zero, concurrency to one and wall time to 15 seconds. Only raw model bytes are allowed. There is no companion decoding, extraction, path lookup, mesh expansion or renderer launch. The supervisor drains bounded output, terminates a stalled process group and checks the sentinel and temporary tree. Unexpected projection values fail against the frozen first-run observations. The separate test joins IFC IDs to author facts and FBX fields to earlier wire results.
5. [Measured results](isolation.json) show two identical runs per format, denial of direct sibling reads and writes, metadata, alias reads, file creation and both network and local sockets. Forced overrun at 8,193 output bytes and a shortened 150 ms processing deadline stopped the respective workers. An inert marker was withheld.

## Residual risk

This uses the same external UID with kernel restrictions after trusted startup. It cannot prove safe bootstrap of unreviewed dependencies, isolation of a full native importer, separate tenant identities, aggregate physical memory or disk controls on a fleet, durable evidence custody or cleanup after supervisor loss. The marker is a synthetic test, with no production threat feed or update guarantee. The worker projection cannot establish model validity or import eligibility. A future hostile-input path requires separate scanner and parser boundaries, reviewed images, monitored quotas, storage policy, incident response and independent sign-off. Keep external intake blocked.

## Replay

Use Python 3.12.14 on Debian 13 x86-64 with libseccomp, procfs and the [Lab 06 pinned wheels](../lab06/requirements.txt) in a trusted private directory. From the root run the following. The first command includes the original regression suite. The second needs the original private R1 synthetic pair. Changed exports require separate evidence and will be rejected. The original raw bytes are deliberately excluded from Git.

```sh
export ML06_DEPS=/tmp/ml07deps
bash harness/r2/check.sh
python -B harness/r2/supervisor.py /tmp/r1source | cmp - harness/r2/isolation.json
```

The repository-only suite exercises live inert controls, validates retained projections and replays the [authority](authority/README.md) and [calibration](calibration/README.md) tests. It cannot regenerate the original private outputs.
