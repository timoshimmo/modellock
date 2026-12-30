# R9 · FBX camera custody

For GEO-FR-003, GEO-FR-004, GEO-FR-005 and GEO-FR-008, [compare](compare.py) uses the hash-pinned [R7 FX02 observations](../../r7/fbx/evidence.json) and their [route and build scope](../../r7/fbx/README.md). The [source and export receipts](../../r7/fbx/runs.json) cover two local runs. This replay reads recorded fields only. It does not infer an IFC camera or select the sole remaining view.

Both FBX variants lost active selection. Primary retained its recorded lens and sensor but the world transform and both clip distances changed. The [results](evidence.json) separate selection from named-camera drift. Even the unchanged positive control is a subset match with delivery blocked. Missing, conflicting or ambiguous selection cannot authorize rebinding. A changed input digest or an exception aborts the trial. Keep the original view immutable until independent review of the route, mapping and tolerances.

## Diagnostic model

Hold all 96 authored vertex observations fixed in world metres to isolate camera movement. Invert each recorded affine camera basis using rational arithmetic on the JSON numbers decoded as Python floats. Look down local −Z with +Y up. Assume centred perspective, full recorded sensor, 288 × 192 continuous raster coordinates and origin at top left. Camera type, fit, shift, crop and pixel aspect are not independently captured in R7. This projection cannot attest the actual rendered view.

56 vertices lie within both axial depth ranges. None change depth or raster membership. The maximum absolute horizontal or vertical coordinate difference across this set, including off-screen points, is approximately 0.00005304 px. This observation establishes no acceptable tolerance. Separately, two synthetic points along the authored optical axis at the midpoints between corresponding clip distances change depth classification. Both imported cameras include the near probe and exclude the far probe, reversing the source outcomes. The probes demonstrate a boundary risk outside the measured room vertices. No geometry or appearance conclusion follows.

From the repository root with Python 3.12 run

```sh
set -o pipefail
python -B -m harness.r9.camera.compare | cmp - harness/r9/camera/evidence.json
python -B -m unittest discover -s harness/r9/camera -q
```

The tests challenge selection loss, extra views, changed pose, optics, clipping, malformed fields and stale input. Before relying on this route, capture full projection settings and independently witness the active camera across export, importer and rendered frame. No approved tolerance, identity repair, waiver or release recommendation is implied.
