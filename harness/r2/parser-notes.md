# R2 · Synthetic BIM projection checks

**Scope.** Read only the two locally generated FX02 byte strings from the R1 private archive. The supervisor must authenticate bytes before parsing. Import `parsers` with the pinned IfcOpenShell 0.8.4 environment, single-threaded math settings and the repository's [FBX record reader](../remediation/camera/wire.py) available, then apply worker restrictions. Neither function accepts a path. No companion texture decoding, asset resolution, model conversion, geometry verification or customer intake is authorised by these results.

## Observations

| Input | SHA-256 | Projection |
|---|---|---|
| model.ifc | `3e41b94059281f2be8e6c87ac41c4c48be8726586770972c39fa1511431e1f90` | IFC4 project length in metres. Six distinct GlobalIds in STEP order, covering project #9, building #11, storey #15, furniture #30 and #39, and light fixture #53. |
| model.fbx | `8ee38e0023dc1965c6850aaaecc369ee75640864798cf01a7b153dfcfedfb76f` | Binary 7400. The View model 823627285 connects to camera attribute 253034852. DefaultCamera is Producer Perspective. Focal length 42 mm, near plane 0.09999999552965155 and far plane 999.9999403953552 at 100 cm per unit. |

Use IfcObjectDefinition to include spatial ancestors and project identity. STEP numbers locate records within this file only. The six IDs do not prove the relationship graph, placements or round-trip fidelity. The FBX projection independently reads scalar records without Blender and checks the attribute connection. It reuses the R1 diagnostic implementation. A surviving model named View cannot establish an active camera selection. Keep automatic binding blocked pending separately authored evidence.

## Local smoke check

From repository root, the following equivalent check compares repeated projections in one Python process. Both repeated results matched. The Python audit hook observed no attempted file open, import, socket or subprocess events during parsing. The process had one thread at the two observation points. These observations do not establish native syscall confinement, transient thread behaviour, production isolation or reviewed eligibility. Use the supervisor evidence for the actual containment assessment.

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONPATH=/tmp/ml07deps:harness/r2 python -B -S - <<'PY'
import json, os, sys
from pathlib import Path
from parsers import parse_ifc, parse_fbx
inputs = [Path('/tmp/r1source/model.' + ext).read_bytes() for ext in ('ifc','fbx')]
def audit(event, args):
    if event.startswith(('socket.', 'open', 'import', 'subprocess.')):
        raise RuntimeError(event)
sys.addaudithook(audit)
assert len(os.listdir('/proc/self/task')) == 1
for read, data in zip((parse_ifc, parse_fbx), inputs):
    result = read(data)
    assert result == read(data)
    print(json.dumps(result))
assert len(os.listdir('/proc/self/task')) == 1
PY
```
