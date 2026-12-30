# R11 · Rendered FBX framing diagnostic

GEO-FR-003 / GEO-QA-003 and GEO-FR-004 / GEO-QA-004 remain open. The [R10 camera trial](../../r10/camera/README.md) measured a change in output framing. R11 renders object labels to test the image effect of that change and the limits of image comparison. All [nine PNGs](frames/) are synthetic controls. No external model is accepted.

The [worker](worker.py) uses the hash-pinned R10 worker with three capture hooks. Each case freshly authors, saves and reloads the FX02 room in Blender 4.3.2, exports embedded binary FBX 7400 and imports into an empty scene. The [R7 adapter](../../r7/fbx/job.py) fixes export and import options. [Receipts](receipts.json) give the first run's file lengths and SHA-256 hashes. Native and FBX files are temporary and their bytes may vary. The [replay](replay.py) requires every observed camera record to equal the corresponding pinned R10 record, including the restored imported state checked inside the worker.

For each observation a disposable scene links the unique named camera for diagnostics. It does not choose an active view in the imported scene. A frozen copy of the authored world-space triangles is used in **all** frames to isolate camera and framing changes from imported mesh changes. The twelve solids have separate [emission labels](frames/labels.json). Cycles CPU uses one sample per pixel, seed 711, a box filter, no denoising, zero bounces and the Raw view transform, with 8-bit RGB and dithering off. Resolution is one fifth in both dimensions, preserving pixel aspect, sensor fit, crop and border. The worker checks original camera state after each diagnostic and restores imported framing after staging.

| FX02 | Source | Imported camera | Imported labels differing | Staged labels differing |
|---|---|---|---:|---:|
| Centred | [180 × 120](frames/control-source.png) | [384 × 216](frames/control-imported.png) | 2,831 / 21,600 | [0](frames/control-staged.png) |
| Shifted | [180 × 120](frames/shift-source.png) | [384 × 216](frames/shift-imported.png) | 2,854 / 21,600 | [0](frames/shift-staged.png) |
| Shifted and cropped | [108 × 48](frames/crop-source.png) | [384 × 216](frames/crop-imported.png) | 2,132 / 5,184 | [0](frames/crop-staged.png) |

[Evidence](evidence.json) hashes decoded interleaved RGB bytes before comparison. We compare each output rectangle on the source pixel grid using nearest-neighbour resampling. Counts include aspect, crop, raster sampling and projection effects. They are descriptive and do not define a tolerance. Reapplying just the R10 framing fields gave byte-identical label pixels at this scale while **pose, clip planes, projection and active selection still differed**. No imported geometry assurance, camera rebind or release follows. Independent witnesses should compare full-resolution authored and imported views with confirmed camera authority and explicit conversion records.

Run from the repository root with the R10 Blender installation, Pillow and NumPy. Only the replay needs Blender. The [Lab06 limits](../../lab06/worker.py) apply.

```sh
set -o pipefail
python -B -m harness.r11.camera.replay | cmp - harness/r11/camera/evidence.json
python -B -m unittest discover -s harness/r11/camera -q
```
