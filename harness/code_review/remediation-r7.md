# R7 engineering review · 30 December 2026

From 7aeaf0e, [plan](../build/stage-0-r7.md) and [exit matrix](../../docs/stage-0/remediation-r7.md). Independent BIM and rendering tasks used the same R6 design. The separate engineering board recommended HOLD during integration. It reproduced a Boolean accepted as a numeric zero and identified a potentially unbounded wait for a verifier response. Corrected the coordinate checks and bounded reply length and wait time, then exercised both regressions. No human approval. See the [R4 licence record](../r4/README.md). Revit and independent host validation remain pending.

## New local trials

Follow the [FBX](../r7/fbx/README.md), [IFC](../r7/ifc/README.md), [render](../r7/render/README.md) and [comparison](../r7/assurance/README.md) commands from the repository root. Only original generated inputs. Both authoring paths ran twice. The [registry](../r7/fixtures.csv) indexes six FBX and four IFC exports. The two separate [transport replays](../r7/fbx/transport.json) agreed excluding newly generated source digests. Missing relative images measured zero by zero. Packed textures matched both R6 digests.

The additional [IFC binding](../r7/assurance/bind.py) required all 144 directed triangles under their logical names. Imported binary32 positions agreed with the separate renderer layout. The two-engine rerun matched all recorded frame digests and the plate byte for byte using the proposed view and styling. The nominal design-to-import maximum corner displacement was about 1.19 micrometres FBX and 0.22 micrometres IFC. No tolerance or automatic camera change was approved. Both engines show grain, dark benches and clipped ceiling highlights. Two seeds are insufficient for a quality conclusion.

## Checks

Run in a clean staged archive with the R6 dependencies. The [suite](../r7/check.sh) verifies the historical chain, current digests, replay of stored observations, negative controls, interrupted verifier, registry and Prompt 10. Live exports, renderer and guest execution are separate.

```sh
ML06_DEPS=/tmp/ml07deps R3_NATIVE=1 bash harness/r7/check.sh
/tmp/style07/bin/ruff check harness/r7
git diff --cached --check
```

The two private replay blocks in [R3](remediation-r3.md) ran on a disposable 7aeaf0e archive using /tmp/r7pixels. Both Chromium viewports, 38 reports and two manifests passed. Authority, isolation, precision, publication, IFC, protected observations and image comparisons matched. Four RGB comparisons had zero changed channels. Repeated the [R6 additional commands](remediation-r6.md) with /tmp/vm7.json. The historical VM images, R4 route observations and R5 four-frame replay matched. This guest run covers the earlier fixtures only. No runtime claim extends to outside files.
