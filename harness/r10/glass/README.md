# R10 · Normal-incidence glass control

This generated CPU diagnostic investigates MAT-FR-005 and RND-FR-003 for the [FX02 optical challenge](../../../docs/stage-0/benchmark.md). The [workers](worker.py) construct two smooth, opposing 2 m square interfaces 0.1 m apart. Both sides outside the slab have index 1. A camera at z = 3 m looks vertically down at a 0.5 m orthographic crop. A unit red plane behind the camera at z = 4 m contributes through reflection only. A unit blue plane below the slab at z = −1 m contributes through transmission. Green is a negative control.

For index n, normal-incidence Fresnel reflectance at either interface is r = ((n − 1)/(n + 1))². Summing incoherent internal paths gives transmission (1 − r)²/(1 − r²) and total reflection 2r/(1 + r). The two index transitions cancel radiance scaling. The [trial](trial.py) compares the predicted fractions to linear RGB channel means. Both workers use box filtering, 32 × 32, 128 samples per pixel, seed 101 and no denoising. Cycles 4.3.2 uses zero-roughness GGX glass with up to 12 bounces. Mitsuba 3.7.1 uses smooth dielectric and path depth 13. [Evidence](evidence.json) hashes decoded interleaved little-endian RGB float32 pixels in raster order. Temporary EXRs stay local.

| Index | Analytic red / blue | Cycles red / blue | Mitsuba red / blue |
|---|---|---|---|
| 1.5 | 0.076923 / 0.923077 | 0.077141 / 0.922722 | 0.076981 / 0.923019 |
| 2.0 | 0.200000 / 0.800000 | 0.200546 / 0.799408 | 0.201591 / 0.798409 |

Turning off the behind-camera emitter at index 1.5 removed red entirely and left the blue mean unchanged in both engines. Culling such an emitter on camera visibility alone loses the reflected contribution. Maximum absolute channel residual was 0.000593 or less for Cycles and 0.001592 or less for Mitsuba. These single-seed results include Monte Carlo and finite-depth effects. They establish no product tolerance. Oblique incidence, absorption, rough glass, room-scale reflections, imported material conversion and human quality review remain open. Delivery stays blocked.

## Replay

Use the R9 Linux CPU dependencies and [Lab09 worker limits](../../lab09/limit.py). Run from the repository root with Bash.

```sh
set -eo pipefail
python -B -m unittest discover -s harness/r10/glass -q
MI_DEPS=/tmp/deps09 PYTHONPATH=/tmp/exr09 python -B -m harness.r10.glass.trial | cmp - harness/r10/glass/evidence.json
```
