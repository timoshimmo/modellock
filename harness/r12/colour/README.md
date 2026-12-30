# R12 · Lossless linear RGB handoff

This local format check investigates the colour and resolution fields of RND-FR-011 and the [benchmark's output probe](../../../docs/stage-0/benchmark.md). It applies to the R12 generated FX04A jobs only. Delivery stays blocked. An EXR at 1920 × 1080 cannot establish a Final profile, calibrated colour, accepted geometry or rendering quality.

The [writer and verifier](exr.py) expect trusted, local, finite, nonnegative, nonblank RGB half arrays from either engine. The caller supplies a frozen job SHA-256 digest, engine name and sample count separately. Only the synthetic ramp uses the fixture shape of 8 × 4. A fresh private file receives a single scanline part, lossless ZIP compression, unit pixel aspect, coincident full-frame windows, and three full-resolution half channels. The output name must be unused. After exact readback the writer creates an exclusive local link with mode 0600. Errors block the observation. The harness does not process uploaded EXRs.

The standard chromaticities attribute contains float32 xy values for Rec.709 primaries and D65, shared by sRGB. A custom attribute records the assumed scene-linear transfer. No display curve, denoising, white balance or colour conversion is baked into this copy. Metadata describes the nominated working space and cannot verify the upstream colour transform. Other custom fields bind the job digest, engine, sample count, dimensions, delivery status and SHA-256 of interleaved little-endian RGB half bytes in row order. The verifier checks each decoded channel bit-for-bit against the original array, then reports a separate SHA-256 for the resulting file. These records assume a trusted coordinator and provide no external signatures.

[Regression evidence](evidence.json) uses an original synthetic ramp with signed zero, a subnormal and over-unity values. [Tests](test_exr.py) challenge changed pixels, channel precision, alpha, missing or altered metadata, bad inputs and stale job references. Reproduce from the repository root with OpenEXR 3.3.7 and NumPy in Bash.

```sh
set -eo pipefail
PYTHONPATH=/tmp/exr09 python -B -m harness.r12.colour.exr | cmp - harness/r12/colour/evidence.json
PYTHONPATH=/tmp/exr09 python -B -m unittest discover -s harness/r12/colour -q
```
