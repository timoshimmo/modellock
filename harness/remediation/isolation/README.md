# R1 · E02 containment challenge

**E09 row 04 remains FAIL. Stop untrusted intake.** On 28 December 2026 the restricted [Lab 06 worker](../../lab06/worker.py) read and modified a supervisor-created inert sentinel outside its assigned work folder. Both paths were inside the same generated private temporary tree. No unrelated file was targeted. The shared effective user and exposed directory layout do not provide job isolation. The supervisor confirmed the write, withheld promotion and removed the tree.

[Evidence](evidence.json) records the worker digest, probe digest, effective limits and observed outcomes. These are diagnostic checks for SEC-FR-010, ING-FR-002 and ML-002-D5-04. They do not clear AUD-C-05.

| Exercise | Observation | Limit of inference |
|---|---|---|
| Freshness | With a synthetic clock and a 60-second test interval, age 59 reached inert YARA screening. Age 60, stale, missing and future times were withheld. Only the fresh unmarked control staged a marker file. | This probe adds its own admission check. No signed update channel, real malware signatures, trusted clock or production scanner demonstrated. |
| File size | A disposable worker tightened its file cap to 1,024 bytes. The next byte triggered SIGXFSZ and the supervisor observed exactly 1,024 retained bytes. | This is per-file enforcement. Aggregate storage and memory remain unproven. |
| Wall clock | Two independently launched sleepers in a single process group were killed and reaped after a 100 ms timeout following readiness. | This does not prove termination of arbitrary descendants or aggregate resource isolation. |
| Cleanup | Five scratch files existed before cleanup. The entire test directory disappeared after the supervisor closed the attempt. | No claim about supervisor crash recovery, secure erasure or external replicas. |

Observed soft and hard controls were 30 CPU seconds per process, 6 GiB address space, 8 MiB file size before tightening, 256 descriptors, 512 processes per real user and zero core bytes. A limit value alone does not prove effective enforcement. No customer bytes, active malware, network traffic, remote scanning or parser input were used.

## Replay

Use Linux with the pinned Lab 06 dependency directory. The checked-in evidence is the result of the first recorded run on this worker configuration. The replay test checks repeatability, including reproduction of the failure. A green test suite is not a containment pass. A changed environment requires new evidence.

```sh
export ML06_DEPS=/tmp/ml07deps
python -B harness/remediation/isolation/probe.py
python -B -m unittest discover -s harness/remediation/isolation
```

Before resuming intake, Security should witness the same tests in a disposable VM or equivalent sandbox with distinct identities, read-only scoped input and no host workspace access. Demonstrate denied sibling access, per-job process, memory and disk budgets, descendant termination, scanner update trust and cleanup after supervisor interruption. Require independent Security/Privacy and Technical Lead review plus applicable Founder approval. No gate or register changed here.
