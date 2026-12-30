# R8 · Material and light readback

Run from the root with the [R7 dependencies](../../r7/render/README.md) and pipe failure checking enabled.

```sh
set -o pipefail
MI_DEPS=/tmp/deps09 python -B -m harness.r8.materials.probe | cmp - harness/r8/materials/evidence.json
```

[Probe](probe.py) uses the IFC-bound job with an empty seed list to run both scene builders without rendering. [Worker](worker.py) reads back selected shader inputs, assignments, point source parameters, sampling and decoded chart and roughness data. The independent 8-bit patterns check the intended generated inputs. Float hashes pin the observed engine-specific buffers for regression only. Changing engine builds requires fresh inspection. [Observations](evidence.json) refer to this separate rehearsal. They cannot prove what was shaded in a particular frame, BSDF equivalence, spectral accuracy or complete graph integrity. Only generated controls are permitted here.
