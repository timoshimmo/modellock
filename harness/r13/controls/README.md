# R13 · Cycles holdout regions

RND-FR-004. Three additional 120 × 90 regions cover 32,400 disjoint pixels (1.5625% of the 1920 × 1080 frame), outside the [R12 crop](../../r12/region/README.md). Each uses the generated FX04A scene and unchanged Cycles 4.3.2 CPU adapter with 128 samples per pixel, seed 913, no adaptive sampling and no denoising. The worker runs under the Lab 09 limits with a 540-second timeout per region.

The [readbacks](evidence.json) bind each request to its worker, normalized bottom-left Blender borders, full film size and scale, pixel aspect, sampling, and local EXR windows. The worker compares evaluated scene and camera before and after rendering. The report also checks the geometry, UVs, material assignments, camera transform, horizontal field of view and clipping against FX04A. Each file name gives the top-left pixel offset in the full frame. Each file holds 90 top-down rows of 120 interleaved RGB triples in scene-linear little-endian IEEE 754 half precision.

## Comparison with frozen R12 Cycles images

Using the R12 display transform, we compare the [raw and filtered 8-sample images](../../r12/full/README.md) at seed 812 against these unfiltered 128-sample controls. Values are mean and 95th percentile absolute differences across all 32,400 display-channel values per region on a 0–255 scale.

| Top-left (x, y) | Raw mean | Filtered mean | Raw p95 | Filtered p95 |
|---|---:|---:|---:|---:|
| 420, 180 | 6.756 | 2.035 | 23 | 7 |
| 840, 810 | 14.954 | 4.798 | 43 | 16 |
| 1140, 360 | 6.100 | 1.515 | 16 | 4 |

These regions sample one synthetic view. The references retain Monte Carlo noise. Lower display differences alone cannot establish perceptual quality, geometry assurance or Final readiness. Delivery remains blocked.

## Replay

From the repository root in Bash with [R12 dependencies](../../r12/full/README.md), including OpenEXR 3.3.7 in the indicated directory

```sh
set -eu
export OPENBLAS_NUM_THREADS=1 PYTHONPATH=/tmp/exr09
work=$(mktemp -d)
python -B -m harness.r13.controls.run "$work/raw"
python -B -m harness.r13.controls.report "$work/raw" "$work/replay"
for f in evidence.json 420-180.rgb16 840-810.rgb16 1140-360.rgb16; do
    cmp "$work/replay/$f" "harness/r13/controls/$f"
done
python -B -m unittest harness.r13.controls.test_controls
```
