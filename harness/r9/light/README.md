# R9 · Point light radiance control

This synthetic transfer check isolates the warm point source used by the [R7 room](../../r7/render/README.md). Both [CPU workers](worker.py) use a two-metre square diffuse plane, linear reflectance 0.5, no environment, an orthographic view along the surface normal and an isotropic point centred 1 or 2 metres above the plane. Each 32 × 32 image covers the central 0.5 m square, with box filtering, 64 samples per pixel, seed 101, no denoising and 32-bit float linear RGB EXR. No scene assets, models or external data are loaded.

The [reference](trial.py) takes the R7 RGB power vector (1, 0.62, 0.33) × 1.7228845696412018 W. Isotropic intensity I equals power divided by 4π. The outgoing Lambertian radiance at radial offset r from the centre for lamp height d is

    L = 0.5 × I × d / (π × (d² + r²)^(3/2))

This includes incidence cosine and inverse square distance. For crop half-width h, integrating the solid angle yields a finite-area prediction

    Ω = 4 × atan(h² / (d × sqrt(d² + 2h²)))
    mean L = 0.5 × I × Ω / (π × 4h²)

The finite crop explains why doubling height need not quarter its mean. [Tests](test_light.py) independently integrate by midpoint quadrature and check invalid data, source settings and evidence arithmetic. The quadrature tolerance applies only to numerical integration.

[Observed](evidence.json) maximum absolute relative errors of channel means over both heights and the full and central 16 × 16 crops were 2.77 parts per million for Cycles 4.3.2 and 20.99 for Mitsuba 3.7.1. These errors use a single seed and include sampling and floating point effects. No product tolerance was established. This checks the power convention under an ideal diffuse model. It cannot establish real luminaire calibration, spectral fidelity, room appearance, indirect transport or the correctness of production adapters. Delivery remains blocked.

## Reproduce

From the repository root with Lab09 dependencies, Linux CPU and two threads per worker run

```sh
set -euo pipefail
export OPENBLAS_NUM_THREADS=1
python -B -m unittest discover -s harness/r9/light -q
MI_DEPS=/tmp/deps09 PYTHONPATH=/tmp/exr09 python -B -m harness.r9.light.trial | cmp - harness/r9/light/evidence.json
```

The controlled workers run under [Lab09 limits](../../lab09/limit.py). Evidence hashes cover decoded interleaved RGB, row-major little-endian float32. Temporary EXRs are discarded. Review any build or numerical drift before changing the evidence.
