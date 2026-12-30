# R11 · Four simultaneous 2K maps

This local FX04 diagnostic isolates large texture residency and UV orientation for the [benchmark](../../../docs/stage-0/benchmark.md). The [trial](trial.py) generates four original 2048 × 2048 raw RGB8 PNGs in private scratch. Together their 16,777,216 texels require 48 MiB as packed RGB8. Each 16 × 16 grid encodes column, row and a panel-specific checksum. Repeating cells compress well. This exercises decoded size and concurrent bindings only. It does not model disk throughput, heterogeneous production assets, full architectural materials, shared caches or GPU budgets.

[Workers](worker.py) load all four panels into one orthographic scene per CPU engine with nearest sampling and linear emission. The 128 × 128 box-filtered frame uses seed 811, two samples per pixel, no denoising and float32 RGB EXR. Each quarter covers a panel. After rendering, read every texture through the engine API and reconstruct RGB8 hashes in source row order. The controller checks source PNG hashes before and after each run. Missing, duplicate or replaced inputs stop the trial. Compare every frame pixel with an independently reconstructed panel formula in code units. Decoded hash agreement alone cannot attest orientation or sampling.

From the repository root with Lab09 dependencies and Linux limits run

```sh
set -eo pipefail
export OPENBLAS_NUM_THREADS=1 MI_DEPS=/tmp/deps09
work=$(mktemp -d)
PYTHONPATH=/tmp/exr09 python -B -m harness.r11.textures.trial "$work/usage.json" | cmp - harness/r11/textures/evidence.json
python -B -m unittest discover -s harness/r11/textures -q
```

[Resource observations](usage.json) vary with contention. Wall seconds include worker startup, rendering and texture inspection, excluding asset generation. Peak RSS in KiB is reported by each worker before exit and includes runtime overhead and readback allocations. No memory attribution, safe capacity, timing percentile or production approval follows.

## Observations

The first Mitsuba probe used an explicit texture-coordinate translation (0, 1) composed with scale (1, −1) on its default rectangle. All four decoded hashes matched while 15,360 of 16,384 pixels differed by more than half a code in at least one channel. The row ramp collapsed to a single value. The observed EXR's decoded little-endian float32 RGB digest was `92935b5af71a92dbadbe75ff85c3e78df6bf2aa8550771f6b4877f5b3163029a`. The cause inside that configuration remains unresolved.

For the [recorded trial](evidence.json) the generated Mitsuba rectangles instead define their own downward local Y axis and use untransformed bitmap coordinates. This fixes registration on the synthetic panels only. Never apply this basis change to imported geometry. Both engines reproduced all four RGB8 source hashes and all 16,384 rendered pixels within half a code. The largest observed absolute channel differences were 0.000019 codes for Cycles and 0.044434 for Mitsuba. The half-code check tests this integer pattern's reconstruction only. No UV convention or visual tolerance is approved.
