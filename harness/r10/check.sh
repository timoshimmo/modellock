#!/usr/bin/env bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1
sha256sum --quiet -c harness/r10/evidence.sha256
bash harness/r9/check.sh
for suite in camera glass publication views; do
    python -B -m unittest discover -s "harness/r10/$suite" -q
done
python -B -m harness.r10.publication.trial | cmp - harness/r10/publication/evidence.json
python -B -m harness.r10.camera.replay | cmp - harness/r10/camera/evidence.json
if [[ -n ${MI_DEPS:-} ]]; then
    PYTHONPATH="${EXR_DEPS:?}" python -B -m harness.r10.glass.trial | cmp - harness/r10/glass/evidence.json
fi
if [[ -n ${R10_RAW:-} ]]; then
    out=$(mktemp -d)/views
    PYTHONPATH="${EXR_DEPS:?}" python -B -m harness.r10.views.report "$R10_RAW" "$out"
    for file in raw.png filtered.png caster.png evidence.json usage.json; do
        cmp "$out/$file" "harness/r10/views/$file"
    done
fi
python -B -m harness.r10.review
