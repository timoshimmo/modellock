# R11 · In-process view switching

RND-FR-005 / RND-QA-005. [Trial](trial.py) constructs the generated R10 FX04A Mitsuba 3.7.1 CPU scene once. The [worker fragment](switch.py.inc) updates the sensor transform for B and back to A within that scene. The paired [R10 jobs](../../r10/views/README.md) share solid swatches and four lights. Neither has textures. The reusable key includes the versioned adapter, renderer, geometry, appearance and render settings. The full job key additionally fixes view identity and camera. Only the exact A, B, A schedule is eligible. Changed settings or unsupported assets invalidate the experiment. No shared storage or user cache is exposed.

[Readbacks](evidence.json) matched all three original fresh-process camera, object and half-float pixel records at seed 710. Checks cover pose, horizontal field of view, clip planes, triangle input, assignments and UVs. Internal acceleration structures are opaque. These results support scene reuse for this one control only. Timing gains, texture invalidation in a persistent cache, concurrent use, tenant isolation and cross-engine support remain unverified.

Run from the repository root with the R10 lab dependencies and Bash

```sh
set -o pipefail
MI_DEPS=/tmp/deps09 PYTHONPATH=/tmp/exr09 python -B -m harness.r11.reuse.trial | cmp - harness/r11/reuse/evidence.json
python -B -m unittest discover -s harness/r11/reuse -q
```
