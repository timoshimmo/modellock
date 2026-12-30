# R5 review and replay · 30 December 2026

From c95c785, follow the [plan](../build/stage-0-r5.md), [exit matrix](../../docs/stage-0/remediation-r5.md) and [external protocol](../../docs/stage-0/external-validation-r5.md). Scope is engineering evidence for local synthetic fixtures. Separate specialists implemented geometry, appearance and authority experiments. A separate read-only review recommended HOLD while VM execution was underway. Integration checked final VM receipts and compared renderer results. No human gate decision.

The independent reviewer reproduced iterator exhaustion in GPU statistics and acceptance of a retry after terminal success. Updated the calculator to materialize observations once and enforce contiguous nonoverlapping attempts per job, rejecting retries after acceptance or cancellation. Regression tests exercise both. The reviewer also identified the revocation window, fixed-report limitation and fixture-specific camera recovery. These remain explicit exit gaps. BIOS and boot helper matched R3 SHA-256 in a separate check. Added them to future live image checks.

## Repeat from repository root

Use a clean archive of the staged tree, Python 3.12.14, cryptography 50.0.0 and locked native lab dependencies. Run the [R5 suite](../r5/check.sh) with assertions enabled. This chains R4 through the original checks. It checks retained guest observations without booting them. The external schedule has no dispatch function.

```sh
ML06_DEPS=/tmp/ml07deps R3_NATIVE=1 bash harness/r5/check.sh
/tmp/style07/bin/ruff check harness/r5
git diff --cached --check
```

Additional local replays used the last two shell blocks in [R3 review](remediation-r3.md) from a disposable c95c785 archive with comparison output /tmp/r5pixels. Both Chromium viewport tests passed. Isolation, receipt, IFC, precision and private publication byte comparisons passed. Geometry checked 38 reports and two manifests. Four CPU comparisons had zero changed RGB channels. The protected replay plate and observations matched.

```sh
ML06_DEPS=/tmp/ml07deps BONSAI_DEPS=/tmp/b4/deps bash harness/r4/run.sh "$(mktemp -d)/trial"
```

The fresh R4 pair matched stable observations. The separate [VM run](../r5/vm/README.md) used the pinned private R4 B controls with R3_WORK=/tmp/vm5. Both offline guests overlapped and passed, approximately 98 seconds IFC and 134 seconds FBX including emulation. Independent host testing remains pending. The [appearance trial](../r5/appearance/README.md) repeated four frames and matched the committed report and plate byte for byte. Parameter readback does not settle visual fidelity. No commercial authoring workstation, independent reviewer signature, paid service or GPU trial was available.
