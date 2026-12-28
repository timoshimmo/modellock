# E09 · Geometry and scene replay at 5a28c45

**Hold G1 and Stage 1.** This is an AI engineering review using the scene and geometry charters. I contributed coordinate helpers and prior QA fixtures. This repeat checks reproducibility, with no independent human approval or blind corpus. The lab archive, ledger and comparisons are local synthetic controls. All 38 report deliveries remain BLOCKED.

| Exit | Evidence and disposition within the stated scope | Smallest additional check |
|---|---|---|
| 05 | PASS for the explicit provisional option. [ADR-006](../../docs/architecture/adr/ADR-006.md), schema 0.7.0, [site offsets](../../docs/stage-0/scene/coordinates.md) and 14 scene tests. Paired boxes differ in tessellation. SCN-FR-001/002/010, AUD-C-03. | BIM and Geometry review a withheld offset and mirrored instance with measured source landmarks before ratification. |
| 06 | PASS for the synthetic demonstration. Both archive checks and interrupted transaction replay passed. GEO-FR-001/002 and VER-FR-005. | Independently restore a sealed copy and challenge privileged tampering before relying on production custody. |
| 07 | Manifest demonstrated. Full independent inventory remains incomplete under E09. All 10 FBX and 6 IFC occurrence records matched the prior import after ID normalization. Source inventories cover 10 FBX nodes and three IFC meshes. The other three IFC hierarchy nodes lack separate source inventory rows. M20 withheld the missing Lintel. GEO-FR-003/004. | Reconcile independent transforms for all IFC groups, then remove one parent. Retain the failed evidence join. |
| 08 | PASS for the scoped control. UnitA colours alone changed, restore 0 → 1 → 2 preserved scene digest, stale approval tests passed. Deliberate bevel changed faces, slots and vertices. GEO-QA-101/104, AI-FR-006/013. | Repeat on a separately authored shared mesh with an independent witness. |
| 09 | FAIL for qualification. All 33 FBX and 5 IFC labels matched, including blocked outcomes. Both routes missed two of three nonzero linear probes and one of three translation probes against deliberate-edit labels. IFC lacked a camera. GEO-QA-102/103, AUD-C-01. | Geometry and QA freeze a route-specific error model and acceptable miss rates, then run withheld near-boundary controls. |
| 10 | No verified PASS in replay. Full interruption proof outstanding. M22–M24 simulate missing, unavailable and stale evidence. A ledger interruption does not test verifier termination at publication. GEO-FR-010/011, RND-FR-008. | Kill an isolated verifier after staging, replay a stale callback and assert no publication against a real evaluated capture. |

No exception granted. The FBX source audit still reports world colour, view layer, active camera and clip changes. Its maximum source-to-import world matrix coefficient residual was 4.887620548288396e-7 across mixed coefficients. IFC mesh placements were exact. The 2.232e-7 m in [scene evidence](../../docs/stage-0/scene/README.md) measures a different adapter residual. AUD-C-02 admission remains blocked. See [committed reports](../../docs/stage-0/geometry/evidence/summary.json).

## Replay commands and observations

Ran with the existing locked dependencies at /tmp/ml07deps. Fresh private scratch was /tmp/tmp.cNUQnIVEjK. Each check validated 38 reports, two manifests, tint, rollback and evaluation. All 26 lab08 and 14 lab07 tests passed. The comparison below excludes timings and generated occurrence IDs, using source identifiers for manifest joins. IFC source bytes repeated. FBX export bytes differed. Matched decisions do not transfer approval across hashes.

```sh
set -eu
cd /workspace/modellock
umask 077
base=$(mktemp -d)
echo "$base"
export ML06_DEPS=/tmp/ml07deps
python -B harness/lab08/capture.py "$base/private"
python -B harness/lab08/campaign.py "$base/private" "$base/evidence"
python -B harness/lab08/evaluate.py "$base/private" > "$base/evidence/evaluated.json"
python -B harness/lab08/check.py "$base/evidence"
python -B harness/lab08/check.py docs/stage-0/geometry/evidence
python -B -m unittest discover -s harness/lab08
python -B -m unittest discover -s harness/lab07
python -B - "$base/evidence" <<'PY'
import json,sys
from pathlib import Path
def pair(name):
    return [json.loads((root/(name+'.json')).read_bytes()) for root in
            (Path('docs/stage-0/geometry/evidence'),Path(sys.argv[1]))]
for tool in ('fbx','ifc'):
    a,b=pair(tool+'.manifest')
    def inventory(m):
        ids={r['id']:r['sourceId'] for r in m['objects']}
        return {r['sourceId']:(ids.get(r['parent']),*[r[k] for k in
          'kind world local mesh positions connectivity materialBoundaries boundsM'.split()]) for r in m['objects']}
    assert inventory(a)==inventory(b)
    def decisions(rows):
        return {r['id']:(r['expected'],*[r['report'][k] for k in
          'comparison profile importFidelity finalRender delivery'.split()]) for r in rows}
    old,new=pair(tool+'.runs')
    assert decisions(old)==decisions(new)
    x,y=[r['routes'][tool] for r in pair('summary')]
    assert x['dimensions']==y['dimensions']
    for k in ('linearSweep','translationSweep'):
        assert [r['actual'] for r in x[k]]==[r['actual'] for r in y[k]]
        print(tool,k,[r['actual'] for r in y[k]])
    print(tool,len(inventory(b)),len(new),a['source']==b['source'])
    import numpy as np
    src=json.loads((Path(sys.argv[1]).parent/'private'/(tool+'.json')).read_bytes())['source']['inventory']
    expected=({o['lab_id']:o['world_matrix'] for o in src['objects'].values()} if tool=='fbx'
              else {o['guid']:o['placement_m'] for o in src})
    seen={r['sourceId']:np.array(r['world']).reshape(4,4) for r in b['objects']
          if tool=='fbx' or r['kind']=='MESH'}
    assert seen.keys()==expected.keys()
    print(tool,'source world max',max(np.max(np.abs(seen[k]-np.reshape(expected[k],(4,4)))) for k in seen))
a,b=pair('evaluated')
assert {k:v['differences'] for k,v in a['cases'].items()}=={k:v['differences'] for k,v in b['cases'].items()}
PY
```
