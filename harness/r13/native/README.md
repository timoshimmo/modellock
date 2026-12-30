# FX04A · full film at 128 samples per pixel

**Local PREVIEW, unverified, delivery blocked.** This CPU experiment reaches the [candidate raster and sample count](../../../docs/stage-0/benchmark.md) on one generated four-light room. Mitsuba 3.7.1 uses the experimental R12 adapter. Neither the engine nor this tiled variant has approval for Final. The matched Cycles full frame remains at eight samples.

## Inspect the images

- [Full raw display](raw.png), [filtered display](filtered.png) and [unfiltered scene-linear EXR](mitsuba.exr). Direct RGB half-float copy with no blending or enlargement. R12 checks the tagged Rec.709/D65 assumption, full windows and exact lossless readback. No measured colour calibration.
- [Overview](comparison.png) shows eight samples, 128 samples and filtered 128 samples, left to right. Each preview averages 3 × 3 pixels in linear space before the fixed display transform.
- [Detail](detail.png) shows eight raw, eight filtered, 128 raw, 128 filtered and a separate 128-sample Mitsuba reference, left to right. Top-left offsets from top to bottom are (870,270), (420,180), (840,810) and (1140,360). Nearest-neighbour enlargement is for inspection only. Scores use original pixels.

## Method

Two lanes rendered disjoint 480 × 180 film crops with the same 1920 × 1080 projection. Row-major seeds 1300–1323 give 265,420,800 requested pixel samples. Each limited process reads only the fixed synthetic job as scene input. The controller checks the job, adapter, captured camera, evaluated scene, crop, sample setting, receipt and EXR windows before assembly. A coverage mask rejects duplicate and missing pixels. The output job digest commits to the ordered input jobs and direct assembly. The raw pixels are retained. The optional OIDN 2 HDR colour-only pass runs once after assembly. All PNGs use R12's display transform (128 × linear RGB, Reinhard per channel, sRGB encoding).

The retained R12 seed 813 region spans the intersection at (960,360). Three new seed 914 regions repeat the [Cycles control](../controls/README.md) rectangles. Together the four separate Mitsuba references cover 56,700 pixels, about 2.73% of the film. Each is a noisy estimate. Sample count, seed and partition change together between rounds. The scene and crop selection limit generalisation. No engine ranking, ground truth or acceptance threshold follows.

## Reproduce

Use the [R12 dependencies](../../r12/full/README.md) and the same CPU environment. Run from the repository root with MI_DEPS, EXR_DEPS and OIDN_LIB set. Keep paths private and new. The 540-second wall limit applies to each process. Hardware or dependency drift can change the pinned output.

```sh
set -eu
export PYTHONPATH="$EXR_DEPS" OPENBLAS_NUM_THREADS=1
d=$(mktemp -d)
python -B -m harness.r13.controls.run "$d/cycles"
python -B -m harness.r13.native.run "$d/tiles"
python -B -m harness.r13.native.run "$d/probes" probes
python -B -m harness.r13.native.report "$d/tiles" "$d/probes" "$d/result"
cmp "$d/result/evidence.json" harness/r13/native/evidence.json
python -B -m harness.r13.native.archive "$d/tiles" "$d/probes" "$d/cycles" > "$d/readbacks.json.gz"
cmp "$d/readbacks.json.gz" harness/r13/native/readbacks.json.gz
python -B -m harness.r13.native.archive
```

[Worker records](readbacks.json.gz) preserve the 30 original requests and scene readbacks. [Usage](usage.json) retains tile hashes, elapsed times and per-worker peak RSS. Timing and raw container digests may vary. The [report](evidence.json) pins decoded pixels. R13 stores the composite and region pixels instead of redundant tile files. This is a local trusted coordinator with shared storage. It cannot attest to remote execution or independently prove that a worker produced a claimed image.

## Findings

Mean absolute differences in 8-bit display channels against the four unfiltered Mitsuba references follow. [Evidence](evidence.json) also includes channel p95 and separate cross-engine comparisons.

| Offset | Raw 8 | Raw 128 | Filtered 8 | Filtered 128 |
|---|---:|---:|---:|---:|
| 870,270 | 12.538 | 4.384 | 3.257 | 3.159 |
| 420,180 | 17.654 | 5.552 | 4.582 | 4.119 |
| 840,810 | 17.604 | 7.922 | 6.142 | 5.863 |
| 1140,360 | 9.620 | 4.116 | 2.987 | 2.984 |

Raw grain decreases substantially in these regions. Filtering narrows the difference between sampling budgets. The strongest filtered improvement is on the vertical strips. The pale wall changes little and its filtered difference to Cycles actually increases from 2.317 to 2.508. The lower shadow edge retains the largest error. Keep both raw and filtered arms for blinded inspection of edge softness, material detail and noise before changing any preset.

For each join, subtract the matching R12 eight-sample display from the R13 display. Average the absolute change in this residual across the join and compare with the mean of its two immediate neighbours. The largest absolute departure across eight joins is about 0.745 raw and 0.104 filtered channel units. At the independent seed 813 intersection, filtered horizontal residual steps before, across and after the join are 4.87, 5.06 and 5.03. Vertical values are 5.97, 5.60 and 5.13. Noise, edges and averaging can mask local defects. This cannot establish equivalence to a monolithic 128-sample render.

Two concurrent lanes took 621.81 seconds wall including launch and receipt checks. Worker durations total 1,145.14 seconds. Peak individual worker RSS was 134,320 KiB. Full-film filtering took another 32.34 seconds. These are single observations with competing lab processes. No cloud GPU, end-to-end tail latency or cost was measured.
