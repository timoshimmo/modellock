#!/usr/bin/env bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1
sha256sum --quiet -c harness/r8/evidence.sha256
bash harness/r7/check.sh
for suite in regions blind materials quality; do
    python -B -m unittest discover -s "harness/r8/$suite" -q
done
python -B -m harness.r8.regions.project | cmp - harness/r8/regions/evidence.json
work=$(mktemp -d)
python -B -m harness.r8.blind.packet "$work/review"
if [[ -n ${MI_DEPS:-} ]]; then
    python -B -m harness.r8.materials.probe | cmp - harness/r8/materials/evidence.json
fi
if [[ -n ${R8_RAW:-} ]]; then
    PYTHONPATH="${EXR_DEPS:?}" python -B -m harness.r8.quality.report "$R8_RAW" "$work/report"
    for f in "$work"/report/*; do
        cmp "$f" "harness/r8/quality/${f##*/}"
    done
fi
python -B -m harness.r8.review
