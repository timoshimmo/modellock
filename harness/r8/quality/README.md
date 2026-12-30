# R8 · FX02 rendering experiment

[Comparison](comparison.png) reads left to right as Cycles 4.3.2 and Mitsuba 3.7.1. From top to bottom

1. R7 settings, 24 samples per pixel per seed. All four new raw frame hashes and the display pixels match [R7](../../r7/render/README.md).
2. 192 samples with the same display settings. Noise remains visible, especially near the benches.
3. Same 192 frames with a brighter midrange and softer highlight rolloff.
4. CPU Open Image Denoise 2.4.1 RT (HDR, colour only) on the linear mean before the new display transform. The grain recedes but bench and wall boundaries look softer. Inspect fine texture loss and possible hue changes before adoption.

All eight generated half-float RGB frames are preserved as headerless little-endian interleaved .rgb16 in raster order, 192 rows by 288 columns. The filename gives engine, samples and seed. [Tests](test_quality.py) reconstruct linear measurements and unfiltered display rows directly from these bytes. Only the separately authored Primary camera and look accompany the [imported triangles](../../r7/assurance/bind.py). Same room, adapters, textures, warm light proxy, clipping and seed pair (101 and 202) in each arm. No imported camera custody or photometric calibration.

| CPU | Linear mean absolute seed difference, 24 → 192 | Global saturated pixels, 192 legacy → filtered | Median bench code, 192 legacy → filtered | Two-frame batch seconds, 24 → 192 |
|---|---|---|---|---|
| Cycles | 0.000639 → 0.000222 | 369 → 0 | 38.9 → 75.9 | 21.07 → 145.35 |
| Mitsuba | 0.000831 → 0.000331 | 424 → 0 | 41.3 → 79.3 | 4.04 → 21.40 |

[Measurements](evidence.json) compare absolute channel differences before processing. Two seeds cannot establish convergence or reference accuracy. Legacy clips 32 times the linear mean at unity. The new curve uses x/(1+x) per channel with x equal to 128 times linear RGB. Both encode sRGB to 8 bits. Count pixels with any channel at 255. Lower clipping follows the display curve and says nothing about recovered radiance. Bench statistics use Rec.709 weights on encoded values over [5,464 projected pixel centres](../regions/README.md). Neither brightness nor contrast measures fidelity. [Usage](usage.json) covers one fresh process per pair including startup, with child peak RSS in KiB. Postprocessing excluded. No throughput, GPU price or tail estimate.

## Replay

Use the R7 Linux CPU dependencies, Lab09 OpenEXR and the R4 bpy wheel's OIDN library. See [dependency scope](../../r4/README.md). No library redistribution. From the repository root run

```sh
set -eu
export MI_DEPS=/tmp/deps09 OPENBLAS_NUM_THREADS=1
export OIDN_LIB=/tmp/b4/deps/bpy/lib/libOpenImageDenoise.so.2
work=$(mktemp -d)
for spp in 24 192; do
    for engine in cycles mitsuba; do
        python -B -m harness.r8.quality.run "$work/raw" "$engine" "$spp"
    done
done
PYTHONPATH=/tmp/exr09 python -B -m harness.r8.quality.report "$work/raw" "$work/report"
for f in evidence.json comparison.png {cycles,mitsuba}-{24,192}.png; do
    cmp "$work/report/$f" "harness/r8/quality/$f"
done
```

Fresh timing and memory vary. Investigate pixel drift before replacing any evidence. The four [masked review inputs](../blind/README.md) apply identical processing within each pair. These diagnostic presets do not define product tiers or replace the [benchmark protocol](../../../docs/stage-0/benchmark.md).
