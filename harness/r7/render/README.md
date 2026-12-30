# R7 · FX02 CPU rendering control

The [plate](pair.png) compares Cycles on the left and Mitsuba on the right. Both derive from the [R6 design](../../r6/oracle/README.md) in a separate local test scene. No Revit execution, user model or automatic camera repair. Delivery remains blocked. This is a dimensioned test room with twelve solids, 144 outward triangles and two mirrored bench occurrences baked into world positions. No inference about arbitrary hierarchy preservation follows.

Both adapters check actual mesh coordinates, triangle indices, texture coordinates, material slot names and camera readbacks before and after rendering. The rear wall's negative-Y face occupies its own material group. UVs use a bottom-left convention, reversing V for Mitsuba. The two original bitmap hashes are checked before conversion to local PNG. The chart uses sRGB and the roughness map is linear, both with nearest sampling. Other faces span a unit square per face. Requested Principled inputs come from the design. Runtime texture sampling, BSDF equivalence and light calibration have no independent verification.

The 800 lm point at (3, 2.2, 2.8) uses a warm RGB proxy (1, 0.62, 0.33), divided by its relative luminance and 683 lm/W, with isotropic intensity divided by 4π in Mitsuba. This does not measure 3500 K spectral fidelity. The fixed Primary view looks along positive Y with Z up. Lens 14 mm, sensor 36 × 24 mm, 0.1–10 m clipping. Readback checks predict each engine's binary32 conversions including the residual cosine of a quarter-turn for Cycles. [Recorded results](evidence.json) include horizontal angle differences and projected bounds. All rear wall and bench corners fit the ideal frustum. This test does not establish occlusion or lens model equivalence.

## Reproduce

Linux CPU, Blender 4.3.2 Cycles and Mitsuba 3.7.1 llvm_ad_rgb, two threads, 288 × 192, 24 samples per pixel per seed, seeds 101 and 202, box filter, no denoising, four Cycles bounces and Mitsuba depth five. From the repository root with Lab09 dependencies run

```sh
set -eu
out=$(mktemp -d)/frames
MI_DEPS=/tmp/deps09 PYTHONPATH=/tmp/exr09 python -B harness/r7/render/trial.py "$out"
cmp "$out/evidence.json" harness/r7/render/evidence.json
cmp "$out/pair.png" harness/r7/render/pair.png
python -B -m unittest discover -s harness/r7/render -q
```

The workers inherit [Lab09 limits](../../lab09/limit.py). Compare the two half-float linear RGB samples per engine using mean and 95th percentile of absolute channel differences across pixels. This measures seed variation, with no reference quality threshold. The shared display transform averages both seeds in linear light, applies +5 EV, clips and encodes sRGB. Both images show substantial noise and ceiling highlights clipping in 360 and 419 pixels respectively. Bench detail is dark. Repeat with more samples, a calibrated light and a reviewed display transform before independent blinded scoring. No performance, GPU, cost or production claim.
