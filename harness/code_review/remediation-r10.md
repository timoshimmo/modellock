# R10 engineering review · 30 December 2026

From bc11cc3. [Plan](../build/stage-0-r10.md) and [exit review](../../docs/stage-0/remediation-r10.md). RND-FR-001 through RND-FR-003, MAT-FR-005, GEO-FR-003, GEO-FR-004, RND-FR-008 and VER-FR-009 remain under investigation.

The [five-view pass](../r10/views/README.md) exercises one preview setting across two CPU adapters. The comparison uses unfiltered pixels. Filtering reduced inter-engine disagreement in each view but may obscure fine detail. A separate [glass trial](../r10/glass/README.md) measured normal-incidence reflection and transmission and demonstrated the effect of an off-camera emitter. [Camera trials](../r10/camera/README.md) preserved recorded lens shift but changed framing. [Interruption trials](../r10/publication/README.md) found a pre-commit gap. A durable request receipt blocked private inspection after acceptance through two additional worker interruptions. Before acceptance the caller must retry.

Independent engineering tasks covered camera, glass and interruption work. A separate read-only board assessed the eight Prompt 10 disciplines and recommended HOLD. The board challenged initial trust in the frame directory and stale-view denial coverage. Subsequent replays check frozen job and decoded pixel hashes before processing. Tests now use a complete valid A record before challenging B and reject swapped image hashes. Initial collection still relies on local trust. No product approval or independent host validation follows.

## Checks

Generate new view jobs using the linked guide. For the clean archive pass against original raw batches, from the repository root run

```sh
set -euo pipefail
/tmp/style07/bin/ruff check harness/r10
ML06_DEPS=/tmp/ml07deps R3_NATIVE=1 MI_DEPS=/tmp/deps09 EXR_DEPS=/tmp/exr09 \
OIDN_LIB=/tmp/b4/deps/bpy/lib/libOpenImageDenoise.so.2 R10_RAW=/tmp/views10 R8_RAW=/tmp/r8first bash harness/r10/check.sh
```

The [R3 private replay blocks](remediation-r3.md) used a disposable bc11cc3 archive and /tmp/r10pixels. Both browser sizes, 38 geometry reports, two manifests, authority, isolation, IFC, precision, publication, protected observations and bridge comparisons matched. All four historical RGB comparisons had zero changed channels. Prior VM evidence remains scoped to its recorded fixtures.
