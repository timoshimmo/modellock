# R6 engineering review · 30 December 2026

[Plan](../build/stage-0-r6.md) from 6767318. [Exit decision](../../docs/stage-0/remediation-r6.md) retains HOLD. The Linux workspace search returned the R5 operator header only. No Revit executable or operator workstation was available. The sponsor confirmed the missing record. No requests to external operators, commercial software runs, independent host trials or charges. Autodesk Help returned HTTP 403. The [source register](../r6/vendor/sources.csv) distinguishes four Autodesk repository references and a third-party FBX documentation lead.

BIM discovery, synthetic geometry and platform work had separate owners. The independent engineering reviewer reproduced permissive year-only, placeholder and blank-pair checks. Corrected them, added regression controls, expanded the IFC settings and required both records to clear metadata reconciliation before comparison. The check cannot authenticate reviewers or licences. No sign-off inferred.

## Replay

Use the [R5 prerequisites](remediation-r5.md) and run the following from the repository root. Use a clean staged archive for the suite. The [script](../r6/check.sh) chains all earlier checks including source manifests, governance, native replays, benchmark checks, tests and gate review. Replaying the metadata census confirms missing inputs. It does not contact a workstation.

```sh
ML06_DEPS=/tmp/ml07deps R3_NATIVE=1 bash harness/r6/check.sh
/tmp/style07/bin/ruff check harness/r6
git diff --cached --check
```

The last two private replay blocks in [R3](remediation-r3.md) were run from a disposable 6767318 archive with pixel comparisons written to /tmp/r6pixels. Two browser viewports, 38 geometry reports, two manifests, isolation, authority, IFC, precision, publication, protected image and observation comparisons passed. All four historical RGB comparisons had zero changed channels. New R4 local exports matched the frozen stable observations. The separate R5 four-frame run matched its report and plate.

```sh
set -euo pipefail
source /tmp/vm3/env
export R3_WORK=/tmp/vm5
python -B -m harness.r5.vm.run > /tmp/vm6.json
work=$(mktemp -d)
ML06_DEPS=/tmp/ml07deps BONSAI_DEPS=/tmp/b4/deps bash harness/r4/run.sh "$work/trial"
MI_DEPS=/tmp/deps09 PYTHONPATH=/tmp/exr09 python -B harness/r5/appearance/trial.py "$work/frames"
cmp "$work/frames/evidence.json" harness/r5/appearance/evidence.json
cmp "$work/frames/pair.png" harness/r5/appearance/pair.png
```

The [VM replay](../r6/vm.json) reused the pinned R5 images. Both local guests overlapped, completed within 300 seconds and matched original digests, including the known FBX losses. BIOS and boot helper checks were included. These timings include emulation and host contention. They do not measure cloud GPUs. The new [private decision trial](../r6/fence/README.md) uses R4 Blender diagnostics only. See the [design controls](../r6/oracle/README.md) for synthetic geometry scope and the [operator guide](../r6/revit/README.md) for the four planned exports.
