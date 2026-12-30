# R12 · Native render region

RND-FR-004. Each adapter independently renders one rectangle at 128 samples per pixel from the full 1920 × 1080 FX04A lens. Top-left pixel coordinates span [870,1050) × [270,405). Cycles uses normalized bottom-left render borders with crop enabled. Mitsuba uses the film offset and crop size. [Readback](evidence.json) checks the requested resolution, sample count, bounds and R10 evaluated geometry and pose. Both EXR windows are local inclusive [0,0] to [179,134]. The original pixel positions require the job record.

The [unfiltered pair](pair.png) shows Cycles on the left. Mean display-channel disagreement was 3.744 codes. The first Mitsuba preflight stopped before rendering on vector serialization. Converting the vector to a list fixed it. The [follow-up](repeat/evidence.json) uses disjoint seed 813 against the same frozen full-frame images. Both sets preserve interleaved little-endian half-float RGB in raster order. The crop covers only 1.17% of the image. No progressive delivery, general crop support or Final approval follows.

From the repository root with the [full-frame dependencies](../full/README.md) and Bash

```sh
set -eu
export MI_DEPS=/tmp/deps09 OPENBLAS_NUM_THREADS=1
work=$(mktemp -d)
for seed in 812 813; do
    for engine in cycles mitsuba; do
        python -B -m harness.r12.region.run "$work/$seed" "$engine" "$seed"
    done
done
PYTHONPATH=/tmp/exr09 python -B -m harness.r12.region.report "$work/812" "$work/region"
PYTHONPATH=/tmp/exr09 python -B -m harness.r12.region.holdout "$work/813" "$work/repeat"
for f in evidence.json cycles.rgb16 mitsuba.rgb16; do
    cmp "$work/region/$f" "harness/r12/region/$f"
    cmp "$work/repeat/$f" "harness/r12/region/repeat/$f"
done
cmp "$work/region/pair.png" harness/r12/region/pair.png
```
