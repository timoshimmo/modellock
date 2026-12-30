# R10 · Off-axis camera and frame custody

GEO-FR-003 / GEO-QA-003 and GEO-FR-004 / GEO-QA-004 remain unresolved. The [R9 projection study](../../r9/camera/README.md) fixed the same hypothetical raster on both sides. This fresh [Blender trial](worker.py) measures each side's own frame settings. Only local synthetic FX02 rooms from the [R6 design](../../r6/oracle/evidence.json) using the [R7 adapter](../../r7/fbx/job.py). Blender 4.3.2, io_scene_fbx 5.12.5, embedded textures, binary FBX 7400, factory settings and the [Lab06 limits](../../lab06/worker.py). No external input, compatibility grant or independent host isolation.

Each case saves and reloads its native scene, checks exact camera readback, exports and checks again, then resets to an empty factory scene before import. [Receipts](receipts.json) give byte lengths and SHA-256 hashes of the six generated files on the recorded run. File bytes vary across runs. Temporary assets are discarded. [Evidence](evidence.json) stores repeatable observations with render size and scale, border and crop, pixel aspect, active selection, object and logical names, evaluated pose, projection matrix, type, lens, sensor dimensions and fit, shift and clipping.

| FX02 variant | Authored optical axis | Imported optical axis | Staged optical axis |
|---|---|---|---|
| Centred | 0.5000, 0.5000 | 0.5000, 0.5000 | 0.5000, 0.5000 |
| Shift (+1/8, −1/16) | 0.3750, 0.40625 | 0.3750, 0.3889 | 0.3750, 0.40625 |
| Shift, vertical fit, 80%, 1:1.25 pixels and crop | 0.3958, 0.4375 | 0.3750, 0.3889 | 0.3958, 0.4375 |

Values are normalized from top left before cropping. For the local −Z axis and Blender perspective matrix P, use ((1 − P02)/2, (1 + P12)/2). The recorded horizontal-fit shift survives, yet the Y location moves about 1.74% of frame height as the scene switches from 900 × 600 to 1920 × 1080. All three imported scenes lack an active camera. The third loses the non-default crop, aspect, fit and scale. These are observed round-trip outcomes. They cannot distinguish exporter omission from importer behaviour or factory defaults.

The temporary staged diagnostic reapplies only authored frame settings and sensor fit, checks the remaining changes and restores the entire recorded imported camera state by readback. Pose, projection matrix, clipping and selection still differ. No camera rebind, source update, accepted tolerance, verified render or delivery. The trial does not attest image pixels, external camera identity, animation or unmeasured optical effects. Obtain independently witnessed import and rendered-frame observations before a route decision.

From the repository root run

```sh
set -o pipefail
python -B -m harness.r10.camera.replay | cmp - harness/r10/camera/evidence.json
python -B -m unittest discover -s harness/r10/camera -q
```
