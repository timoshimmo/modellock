# R12 engineering review · 30 December 2026

From b5c72b0, [plan](../build/stage-0-r12.md) and [Prompt 10](../../docs/stage-0/remediation-r12.md). This pass investigates RND-FR-001, RND-FR-002, RND-FR-004, GEO-FR-003 and GEO-FR-004. It changes no product preset, approval or compatibility grant.

[Native rendering](../r12/full/README.md) compares one scene at eight samples with [128-sample crops](../r12/region/README.md). Separate specialist tasks covered crop settings, [EXR metadata](../r12/colour/README.md) and [boundary probes](../r12/geometry/README.md). A separate read-only Prompt 10 engineering board considered all eight disciplines and recommended HOLD. It flagged the shared seed, unequal sampling budgets and missing direct crop identity checks. The comparison now requires matching recorded crop settings and a pinned decoded hash. A fresh disjoint seed reproduced the reduction in crop disagreement. Full-resolution repetitions, calibrated references and two human reviews remain open.

## Validation

The linked guides reproduce the jobs. For the clean archive with the existing local scratch paths run in Bash

```sh
set -euo pipefail
/tmp/style07/bin/ruff check harness/r12
ML06_DEPS=/tmp/ml07deps R3_NATIVE=1 MI_DEPS=/tmp/deps09 EXR_DEPS=/tmp/exr09 \
OIDN_LIB=/tmp/b4/deps/bpy/lib/libOpenImageDenoise.so.2 R12_HOLDOUT=/tmp/hold12 \
R12_REGION=/tmp/region12 R12_RAW=/tmp/full12 R11_RAW=/tmp/jobs11 \
R10_RAW=/tmp/views10 R8_RAW=/tmp/r8first bash harness/r12/check.sh
```

The [R3 private replay blocks](remediation-r3.md) used a disposable b5c72b0 archive with /tmp/r12pixels. Both Chromium viewport checks, 38 reports and two manifests passed. Four historical RGB comparisons had zero changed channels. The bridge archive and plate are checked separately. No new independent host trial or external intake.
