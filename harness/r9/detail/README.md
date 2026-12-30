# FX02 · Does adding surface information preserve detail?

[Comparison](comparison.png) shows Cycles 4.3.2 on the left and Mitsuba 3.7.1 on the right. Top row uses [R8](../../r8/quality/README.md) colour-only OIDN. Second uses the same input with albedo and world normals. Third averages the R8 colour-only filter over four orientations. Bottom is a separate noisy, unfiltered sample mean. All rows use the R8 display curve on 288 × 192 linear RGB.

## Protocol

Keep the generated IFC triangle binding, authored camera, lighting and colour transform fixed. Filter only the two R8 192-sample frames per engine (101 and 202) averaged in linear light. [Guides](guides.py) intersect the pinned room boxes at four quarter-pixel offsets, average their face normals and linear base colours, and reconstruct the front chart's nearest sRGB texels. These first-hit estimates approximate albedo on metals and omit interreflection. Box projection must agree at all resolved centres with [R8 triangle visibility](../../r8/regions/README.md). Neither guide is an engine pass or a geometry verification result. [CPU filter](filter.py) adapts the R8 OIDN RT binding with clean auxiliary inputs.

Compare to seeds 303 and 404, 64 samples each, rendered with the same R7 adapters under Lab09 limits. The first proposed 256-sample pair was abandoned when Cycles projected over the worker budget. Discarded that profile for both engines before comparing quality. This leaves substantial uncertainty. The comparison cannot establish ground truth, convergence, physical accuracy or human preference. After inspecting the first scores, we added an exploratory comparison. Filter the original, horizontally reversed, vertically reversed and doubly reversed inputs independently, restore orientation and average in linear light. Freeze all candidates before the [second comparison](repeat/evidence.json) with two new seeds 505 and 606 at 32 samples each. This repeat uses the same scene, not an independent fixture.

[Evidence](evidence.json) reports absolute and root mean squared differences in 8-bit display channels. Boundary MAE uses both sides of each resolved horizontal or vertical object-ID transition (2,244 pixels). Four tied rays are excluded from the boundary mask. The metric omits within-object texture edges. Individual scores compare to each reference seed separately. Raw half floats follow the [R8 layout](../../r8/quality/README.md) with seed in the filename. CPU wall times and peak child RSS in [Cycles](cycles.json) and [Mitsuba](mitsuba.json) include process startup and concurrent load, excluding filtering. No GPU or queue trial. Use the [benchmark](../../../docs/stage-0/benchmark.md) before any profile decision.

## Replay

Use the Linux CPU and lab dependencies from R8. Run from the repository root with Bash.

```sh
set -eu
export OPENBLAS_NUM_THREADS=1 MI_DEPS=/tmp/deps09
export OIDN_LIB=/tmp/b4/deps/bpy/lib/libOpenImageDenoise.so.2
work=$(mktemp -d)
for engine in cycles mitsuba; do
    python -B -m harness.r9.detail.run "$work/raw" "$engine"
    python -B -m harness.r9.detail.run "$work/repeat" "$engine" repeat
done
PYTHONPATH=/tmp/exr09 python -B -m harness.r9.detail.report "$work/result" "$work/raw" "$work/repeat"
python -B -m harness.r9.detail.timing
for f in repeat/{evidence.json,comparison.png,{cycles,mitsuba}-{505,606}.rgb16} evidence.json comparison.png {cycles,mitsuba}{,-ensemble}.png {cycles,mitsuba}-{303,404}.rgb16; do
    cmp "$work/result/$f" "harness/r9/detail/$f"
done
```

Omit both raw directory arguments to reuse archived frames. Without OIDN_LIB this offline mode only remeasures archived candidate pixels. New processes produce different timing and memory records. Withhold on drift.

## Results

Display MAE against the linear mean of each reference pair, encoded with the common curve. Each column gives whole image / boundary.

| Reference and engine | R8 | Guided | Four orientations |
|---|---:|---:|---:|
| Initial Cycles | 3.527 / 4.649 | 3.654 / 4.786 | 3.499 / 4.628 |
| Initial Mitsuba | 4.292 / 5.126 | 4.473 / 5.399 | 4.264 / 5.085 |
| Repeat Cycles | 4.885 / 6.046 | 4.987 / 6.227 | 4.866 / 6.033 |
| Repeat Mitsuba | 5.825 / 6.818 | 5.984 / 7.051 | 5.803 / 6.772 |

The guide sharpens some edges visually but increases disagreement across both comparisons. The four-orientation average reduces whole-image disagreement by about 0.38% on the repeat in each engine. [Single local timings](timing.json) include OIDN setup per call under contention. Four orientations took 1.93 vs 1.04 seconds on the Cycles frame and 2.52 vs 0.38 on Mitsuba. Guide generation alone took 6.75 seconds. These are observations in fixed execution order with cache effects. Keep R8 as baseline pending independent views, repeated timings and human review.
