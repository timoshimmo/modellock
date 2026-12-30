# R11 · Repeated architectural previews

[Two-seed preview](pooled.png) compares Cycles 4.3.2 on the left with Mitsuba 3.7.1 llvm_ad_rgb on the right. Rows show neutral steps, the IFC-bound room, exterior colonnade, four-light interior A and translated view B. Geometry, camera, materials, lighting and the 640 × 360 box-filtered profile follow the [R10 controls](../../r10/views/README.md). Only the room uses imported triangles. All cameras are authored for the lab. The [separate texture exercise](../textures/README.md) uses its own scene.

## Measurement

The [plan](../../build/stage-0-r11.md) fixes the split before comparison. The [launcher](run.py) adds 20 new frames to ten R10 captures. The complete Quick Preview set contains three seeds per view per engine, each with 16 samples per pixel and no in-engine denoising. Seed 710 is the prior R10 observation. Two concurrent lanes use seeds 711 and 712. Engine order within each view follows the seeded Python shuffle recorded in [evidence](evidence.json). Reused engine seed numbers do not guarantee the same rays.

Measure three images against the [unfiltered 712 reference](reference.png) within each engine and view.

1. The [raw R10](../../r10/views/raw.png) image from seed 710.
2. The [filtered R10](../../r10/views/filtered.png) image from seed 710.
3. The linear mean of 710 and 711 processed once by the same R8 colour-only OIDN RT HDR filter at R10 dimensions. This costs two rendering passes, equivalent to 32 input samples per pixel.

The common R8 display transform applies x/(1+x) to x = 128 times each linear RGB channel before sRGB encoding. The report records mean and 95th percentile absolute differences in 8-bit display channels. A single held-out 16-sample image is noisy. Lower disagreement does not prove photorealism, preserved detail, correct geometry or a preference. The [review packet](../blind/README.md) uses the original unfiltered 710 controls only. No scores collected.

## Provenance and resource scope

The [report](report.py) checks each job and capture against R10 and rejects mismatched view geometry, settings, worker and texture bytes. New jobs hash each private batch's inputs, readback, usage and EXR immediately after the worker exits. This assumes trusted local scratch and coordinator. The report freezes decoded little-endian half-float RGB hashes for subsequent comparisons. Signatures and independent custody remain open. The repository stores display plates and metrics. Raw EXRs remain local.

[Usage](usage.json) gives process wall seconds and peak child RSS in KiB including startup under Lab09 controls. The candidate timing covers combining frames, denoising and encoding RGB values, excluding disk writes. Two threads per render on the local Xeon host. The original run and repeats had different concurrent loads. P50 and P95 use linear interpolation across three observations per arm. They cannot estimate operational tails, cost, GPU throughput or interactive latency. This is an unscored partial [benchmark](../../../docs/stage-0/benchmark.md). No Final arm, approved quality tiers or production selection.

## Reproduce

Use the [R10 instructions](../../r10/views/README.md) first if the original scratch jobs are absent. Set R10_RAW to the directory containing FX01 through FX04B. Run from the repository root with Bash.

```sh
set -eu
export OPENBLAS_NUM_THREADS=1 MI_DEPS=/tmp/deps09
export OIDN_LIB=/tmp/b4/deps/bpy/lib/libOpenImageDenoise.so.2
work=$(mktemp -d)
python -B -m harness.r11.preview.run "$work/jobs" 711 &
pid=$!
python -B -m harness.r11.preview.run "$work/jobs" 712
wait "$pid"
PYTHONPATH=/tmp/exr09 python -B -m harness.r11.preview.report "${R10_RAW:?}" "$work/jobs" "$work/result"
for f in evidence.json pooled.png reference.png; do
    cmp "$work/result/$f" "harness/r11/preview/$f"
done
python -B -m unittest discover -s harness/r11/preview -q
```

Timings and file-level EXR metadata may vary. Retain any drift for investigation.

## Measured differences

Mean absolute channel difference from seed 712 in display codes, single filtered → two-seed filtered. Each arm contributes the same number of channels.

| View | Cycles | Mitsuba |
|---|---:|---:|
| FX01 | 3.377 → 3.373 | 5.988 → 5.987 |
| FX02 | 8.740 → 8.727 | 9.917 → 9.925 |
| FX03 | 3.334 → 3.292 | 6.058 → 6.010 |
| FX04A | 8.565 → 8.496 | 12.288 → 12.195 |
| FX04B | 8.081 → 8.026 | 11.758 → 11.691 |

Across the ten arms, raw 710 averaged 10.262, filtered 710 averaged 7.811 and the pooled candidate averaged 7.772. The second pass reduced mean disagreement by 0.49% relative to the filtered baseline. Mitsuba FX02 worsened slightly. The small mixed change and extra render pass do not justify a preset change. Test calibrated, independently scored views before adopting either approach.
