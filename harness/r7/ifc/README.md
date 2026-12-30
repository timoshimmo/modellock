# R07-IFC · R7 local authoring subset

30 December 2026 UTC. Engineering rehearsal only. Two original [R6 synthetic designs](../../r6/oracle/README.md) supplied the dimensions and swatches. Each trial authored new meshes under the local headless Blender 5.1.0 Python module with Bonsai 0.8.5, using its IFC4 create, class assignment and save operators. [R4 dependency and licence records](../../r4/README.md) apply. No Revit model, customer assets, external intake or redistribution of third-party packages. No route or release approval. Never repurpose these workers for supplied files.

## Representation and limits

[Author](export.py) builds twelve outward-triangulated box meshes per design with the original logical names and world coordinates in right-handed Z-up metres, using default project hierarchy and Design Transfer View. These are IfcBuildingElementProxy objects. The geometry represents the doorway via separate solids and bakes the mirrored bench occurrence into world coordinates. The design handoff omits native levels, parent transforms, symbol sharing, opening semantics, local mirror signs, independent site controls and geographic placement. IDs are created per export. FX01 has no assigned materials. FX02 transfers the nominal material slots as named surface styles, converting sRGB swatches to linear colour. The handoff omits the UV chart, linked roughness map, other PBR parameters, light and camera. There are no direct IfcMaterial associations. These are deliberate scope limits and do not establish that Bonsai cannot support the omitted content.

A separate [reader](read.py) runs IfcOpenShell 0.8.4 for each new IFC. It checks writer headers, schema, metre unit, validator diagnostics, entity count, names and unique GlobalIds against each run's private author sidecar. No EXPRESS rule assurance or separate implementation is implied. The [comparison](record.py) checks directed world triangles against binary32 positions derived from the original millimetre coordinates, allowing cyclic face starts, vertex permutations and triangle order. A changed diagonal, reversed winding, duplicate corner or missing occurrence fails this control. The distance to the exact design is reported separately. There is no approved tolerance or general geometry result.

During commissioning, project creation invalidated the first material handles. The corrected author creates swatches after project creation. Both FX02 trials restarted after this change. FX01 has no materials and was retained from before that sequencing change. Only completed authoring and reader pairs contribute results.

## Repeat from repository root

Use the pinned private Linux dependencies in the R4 procedure. The socket and resource restrictions are those of Lab06 with a registration budget of 120 CPU seconds. Filesystem and operator identities are shared. Both the R4 and R7 workers may report missing optional Brick or SQL modules. The restricted startup context follows R4. Do not admit a new build without review.

```sh
set -euo pipefail
export BONSAI_DEPS=/tmp/b4/deps ML06_DEPS=/tmp/ml07deps
work=$(mktemp -d)
for run in a b; do
    bash harness/r7/ifc/write.sh "$work/$run"
    bash harness/r7/ifc/read.sh "$work/$run"
done
python -B harness/r7/ifc/record.py "$work/a" "$work/b" > "$work/report.json"
python -B - "$work/report.json" <<'PY'
import json, sys
from pathlib import Path
saved=json.loads(Path("harness/r7/ifc/evidence.json").read_text())
fresh=json.loads(Path(sys.argv[1]).read_text())
for data in (saved,fresh):
    for row in data.values():
        row.pop("runs")
if saved!=fresh:
    raise SystemExit("IFC observation drift")
PY
python -B -m unittest discover -s harness/r7/ifc -q
```

Compare each payload excluding runs with the [retained observations](evidence.json). Raw hashes, time and GUIDs are per-run. The original run inventories bind byte lengths and SHA-256 for IFC files, sidecars and stable observations. Repeat readback bytes must agree exactly. Reopen on drift and preserve unresolved losses. Separate QA, signed rights, full application controls and approval remain pending.
