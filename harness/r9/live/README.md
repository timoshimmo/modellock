# FX02 · Live appearance readback

[R8's probe](../../r8/materials/README.md) observed a setup-only job. This replay uses both actual 24-sample CPU paths, the [IFC-bound design](../../r7/assurance/bind.py), original textures and the two original seeds. Only generated controls are accepted. RND-FR-001 and RND-FR-002 remain under investigation.

[Replay](replay.py) pins both R7 adapter files before inserting two observation calls into private copies. Each call executes in the worker that owns the render. The first reads selected shader, texture, assignment and point light properties just before the render call. The second repeats the readback after the EXR write and geometry and camera comparison. Each property set must match the R8 expected subset. [Evidence](evidence.json) preserves the ordered seed, phase and sample count with the SHA-256 of each complete observed subset using the R7 sorted JSON convention. Resolve each digest against the matching engine's runtime field in [R8](../../r8/materials/evidence.json). Frame digests cover decoded little-endian half-float RGB in raster order and must equal the [R8 reference](../../r8/quality/evidence.json).

These observations cannot detect changes confined to the interval between the two calls or prove the renderer's internal evaluation. Float buffer pins are empirical. No calibrated lighting, whole-graph equivalence, 192-sample live readback, human approval or independent isolation is claimed. Delivery remains blocked.

Run at repository root with the R7 Linux render dependencies and OpenEXR. The original [worker restrictions](../../lab09/limit.py) apply. Treat any exception or mismatch as unresolved.

```sh
set -euo pipefail
export OPENBLAS_NUM_THREADS=1
python -B -m unittest discover -s harness/r9/live -q
PYTHONPATH=/tmp/exr09 MI_DEPS=/tmp/deps09 python -B -m harness.r9.live.replay | cmp - harness/r9/live/evidence.json
```
