# R9 engineering review · 30 December 2026

From 1d7ccbe. [Plan](../build/stage-0-r9.md), [Prompt 10](../../docs/stage-0/remediation-r9.md) and [benchmark scope](../../docs/stage-0/benchmark.md). Investigates RND-FR-001, RND-FR-002 and GEO-FR-003 through GEO-FR-005. No changed rights, engine selection, verified acceptance or human approval.

Separate engineering tasks delivered [live adapter observations](../r9/live/README.md), [analytic light controls](../r9/light/README.md) and [camera challenges](../r9/camera/README.md). Both 24-sample adapters reproduced R8 across four frames and eight shader observations. The light model agreed with analytic radiance on synthetic diffuse patches. No observed room vertex changed depth membership, but two synthetic probes reversed near and far classifications in each FBX variant. Missing active view selection alone blocks adoption.

A separate read-only Prompt 10 review across architecture, BIM, scene, geometry, rendering, security, QA and Product recommended HOLD. It challenged the single-view evidence, limited shader scope and use of already inspected references. The [detail experiment](../r9/detail/README.md) retained the unsuccessful guided results and added unseen seeds and wall times for the follow-up. Keep R8 as a research baseline. Require measured lighting and blinded multi-view scoring before any preset decision. No new VM generation or independent host trial. The earlier isolation results remain scoped to historical fixtures.

## Checks

See the four linked guides for generation commands. For the clean Git archive with native replay and original R8 batch records run

```sh
set -euo pipefail
/tmp/style07/bin/ruff check harness/r9
ML06_DEPS=/tmp/ml07deps R3_NATIVE=1 MI_DEPS=/tmp/deps09 EXR_DEPS=/tmp/exr09 \
OIDN_LIB=/tmp/b4/deps/bpy/lib/libOpenImageDenoise.so.2 R8_RAW=/tmp/r8first bash harness/r9/check.sh
```

Additional [R3 private replay blocks](remediation-r3.md) on a disposable 1d7ccbe archive used /tmp/r9pixels. The supervisor timed out on startup under parallel rendering. Retried without changing the worker deadline. Both Chromium sizes, 38 geometry reports, two manifests and four historical RGB comparisons matched. No tolerance relaxed.
