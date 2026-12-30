# R8 engineering review · 30 December 2026

From adbd8b9, [plan](../build/stage-0-r8.md) and [Prompt 10 decision](../../docs/stage-0/remediation-r8.md). Scope includes RND-FR-001, RND-FR-002, GEO-FR-004 and the existing security and verification controls in the matrix. No acceptance status, architecture selection or human approval changed.

The [render replay](../r8/quality/README.md) repeated all R7 raw hashes at 24 samples and lowered linear seed disagreement by 65.2% in Cycles and 60.2% in Mitsuba at 192. The display curve improves bench visibility. Filtered edges look soft. [Visibility](../r8/regions/README.md) excludes four ambiguous rays. The [material probe](../r8/materials/README.md) matched both engines on the selected parameters. [Masked packets](../r8/blind/README.md) were exercised locally. No scores or private assignments are included.

A separate read-only engineering review considered architecture, BIM, scene, geometry, rendering, security, QA and Product. It challenged reuse of low-sample frames and unbound timing records. The report now rejects any reused baseline frame at 192, mismatched batch identity and invalid resource values. The reviewer recommended HOLD. The material rehearsal cannot attest live shading and this single view cannot meet the full benchmark. The next controlled comparison needs imported camera custody, calibrated lighting and independent reviewers. GPU trials require separate authorization.

## Reproduction

Follow the linked commands above. For the integrated replay from a clean archive use Bash with the existing lab dependencies. R8_RAW points to the original four local batch directories, including volatile timings. Use the rendering guide for new batches.

```sh
set -euo pipefail
/tmp/style07/bin/ruff check harness/r8
ML06_DEPS=/tmp/ml07deps R3_NATIVE=1 MI_DEPS=/tmp/deps09 EXR_DEPS=/tmp/exr09 \
OIDN_LIB=/tmp/b4/deps/bpy/lib/libOpenImageDenoise.so.2 R8_RAW=/tmp/r8first bash harness/r8/check.sh
```

The [R3 private replays](remediation-r3.md) used the adbd8b9 archive and /tmp/r8pixels. The four RGB comparisons had zero changed channels. The [additional R6 commands](remediation-r6.md) used /tmp/vm8.json. R4 stable route observations, the R5 plate and evidence, and a fresh R7 FBX report matched. The VM replay uses the historical controls only. No independent host or external intake.
