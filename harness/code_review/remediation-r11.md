# R11 engineering review · 30 December 2026

From a2a21e1, [plan](../build/stage-0-r11.md) and [Prompt 10](../../docs/stage-0/remediation-r11.md). The scope includes RND-FR-001, RND-FR-002, RND-FR-005, GEO-FR-003 and GEO-FR-004. No change to approved thresholds, release status or compatibility claims.

[Preview](../r11/preview/README.md) keeps the original five views and adds two new seeds. The held-out pass is noisy. [Mitsuba reuse](../r11/reuse/README.md) produced the original A, B and A hashes without rebuilding the scene. These results are limited to the fixed, texture-free job pair. Camera and material specialists independently tested [rendered FBX framing](../r11/camera/README.md) and [four simultaneous maps](../r11/textures/README.md). Identical staged image labels masked residual camera differences. A reversed texture appeared despite matching asset digests. The local plane correction is specific to that generated diagnostic. The [QA rehearsal](../r11/blind/README.md) prepared two independent review slots with no human submissions.

A separate read-only board reviewed the eight Prompt 10 disciplines during the render campaign. It recommended HOLD and challenged schedule, seed-role and warm-replay completeness. Checks now bind the lane order and candidate/reference split, require the entire A/B/A sequence and compare each readback and pixel digest to its cold baseline. Local receipts are unsigned. The disk budget is a post-run check and cannot enforce a live volume quota. No prior guest results extend to new workloads.

## Reproduction

Follow the linked lab guides for fresh jobs. In Bash from the root of a clean archive with the lab dependencies and original raw records run

```sh
set -euo pipefail
/tmp/style07/bin/ruff check harness/r11
ML06_DEPS=/tmp/ml07deps R3_NATIVE=1 MI_DEPS=/tmp/deps09 EXR_DEPS=/tmp/exr09 \
OIDN_LIB=/tmp/b4/deps/bpy/lib/libOpenImageDenoise.so.2 R11_RAW=/tmp/jobs11 \
R10_RAW=/tmp/views10 R8_RAW=/tmp/r8first bash harness/r11/check.sh
```

The [R3 private replay blocks](remediation-r3.md) used a disposable a2a21e1 archive with /tmp/r11pixels. Both Chromium viewport checks, 38 geometry reports, two manifests, authority, isolation, IFC, precision and publication comparisons passed. The four historical RGB comparisons had zero changed channels.

All twenty new frames completed. Combining two passes before filtering reduced mean display disagreement with the held-out seed by 0.49% across ten arms. The Mitsuba IFC room regressed slightly. Keep the existing single-pass research baseline. The private bridge plate and observation archive also matched.
