# R12 · Native 1080p diagnostic

[Cycles](cycles.png) and [Mitsuba](mitsuba.png) show the generated four-light FX04A scene. These are sRGB review images with CPU OIDN filtering, rendered at 1920 × 1080 and eight samples per pixel. The proposed [Final profile](../../../docs/stage-0/benchmark.md) requires 128 samples across the full image. Only the [180 × 135 region](../region/README.md) reached that sampling level. No Final, imported-view or customer approval follows.

## What changed

[Detail plate](detail.png) shows Cycles above Mitsuba. Left to right are the raw eight-sample crop, its filtered result and the native 128-sample crop. The initial crop shares seed 812 with the full frame. A second [holdout](../region/repeat/evidence.json) uses seed 813 against unchanged images. Values below are mean absolute differences in 8-bit display channels within each engine. No result is a comparison to ground truth.

| Region reference | Cycles raw → filtered | Mitsuba raw → filtered |
|---|---:|---:|
| Original 812 | 7.857 → 1.713 | 12.530 → 3.242 |
| Disjoint 813 | 7.868 → 1.710 | 12.538 → 3.257 |

Filtering reduces visible grain in this panel. Check edge softening and specular detail in other materials and views before adoption.

[Reduced comparison](comparison.png) shows the original filtered R10 preview on the left and the filtered native frame on the right. Rows follow the detail plate. Average 3 × 3 blocks in linear light before display mapping. Against [R11 seed 712](../../r11/preview/reference.png), disagreement fell from 8.565 to 8.332 in Cycles and 12.288 to 11.988 in Mitsuba. The native arm uses 72 input samples per displayed pixel versus 16. This comparison cannot isolate resolution or establish cost efficiency.

## Reproduction and limits

[Launcher](run.py) uses the unchanged [R10 scene and worker sources](../../r10/views/README.md) with only resolution, sample count and seed changed. Fixed look, authored camera, two CPU threads, fresh processes, existing Lab09 resource limits. [Usage](usage.json) records startup plus render wall time, peak child RSS in KiB and separate colour-only HDR OIDN filter time. Concurrent workloads, one sample per engine, no GPU, invoice or tail estimate.

[Raw Cycles](cycles.exr) and [raw Mitsuba](mitsuba.exr) contain unfiltered half-float RGB. The [colour trial](../colour/README.md) verifies exact round trips under assumed scene-linear Rec.709/D65. The tagged files exclude volatile worker metadata. [Report](report.py) checks worker receipts, R10 readbacks, region settings, pixel hashes and R11 reference plate before comparison. These local digests do not authenticate provenance. Display processing uses the R8 per-channel x/(1+x) curve with x = 128 times linear RGB and sRGB encoding.

From the repository root with [R8 dependencies](../../r8/quality/README.md) and OpenEXR 3.3.7 run in Bash. First follow the region guide and set R12_REGION to its seed 812 directory.

```sh
set -eu
export MI_DEPS=/tmp/deps09 OPENBLAS_NUM_THREADS=1
export OIDN_LIB=/tmp/b4/deps/bpy/lib/libOpenImageDenoise.so.2
work=$(mktemp -d)
for engine in cycles mitsuba; do
    python -B -m harness.r12.full.run "$work/raw" "$engine"
done
PYTHONPATH=/tmp/exr09 python -B -m harness.r12.full.report "$work/raw" "${R12_REGION:?}" "$work/result"
for f in evidence.json comparison.png detail.png {cycles,mitsuba}.{exr,png}; do
    cmp "$work/result/$f" "harness/r12/full/$f"
done
```

Fresh timings will vary. Withhold on drift.
