#!/usr/bin/env bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1
sha256sum --quiet -c harness/r9/evidence.sha256
bash harness/r8/check.sh
for suite in camera live light detail; do
    python -B -m unittest discover -s "harness/r9/$suite" -q
done
python -B -m harness.r9.camera.compare | cmp - harness/r9/camera/evidence.json
out=$(mktemp -d)/detail
python -B -m harness.r9.detail.report "$out"
for f in repeat/{comparison.png,evidence.json} comparison.png cycles.png mitsuba.png {cycles,mitsuba}-ensemble.png evidence.json; do
    cmp "$out/$f" "harness/r9/detail/$f"
done
if [[ -n ${MI_DEPS:-} ]]; then
    for probe in light.trial live.replay; do
        PYTHONPATH="${EXR_DEPS:?}" python -B -m "harness.r9.$probe" | cmp - "harness/r9/${probe%.*}/evidence.json"
    done
fi
python -B -m harness.r9.review
