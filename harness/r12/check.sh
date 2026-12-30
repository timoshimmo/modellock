#!/usr/bin/env bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1
sha256sum --quiet -c harness/r12/evidence.sha256
bash harness/r11/check.sh
export PYTHONPATH="${EXR_DEPS:?Set EXR_DEPS to the OpenEXR 3.3.7 directory}"
for suite in colour geometry region full; do
    python -B -m unittest discover -s "harness/r12/$suite" -q
done
python -B -m harness.r12.geometry.witness | cmp - harness/r12/geometry/evidence.json
python -B -m harness.r12.colour.exr | cmp - harness/r12/colour/evidence.json
if [[ -n ${R12_RAW:-} ]]; then
    work=$(mktemp -d)
    python -B -m harness.r12.region.report "${R12_REGION:?}" "$work/region"
    for f in evidence.json usage.json pair.png cycles.rgb16 mitsuba.rgb16; do
        cmp "$work/region/$f" "harness/r12/region/$f"
    done
    python -B -m harness.r12.region.holdout "${R12_HOLDOUT:?}" "$work/repeat"
    for f in evidence.json usage.json cycles.rgb16 mitsuba.rgb16; do
        cmp "$work/repeat/$f" "harness/r12/region/repeat/$f"
    done
    python -B -m harness.r12.full.report "$R12_RAW" "$R12_REGION" "$work/full"
    for f in evidence.json detail.png comparison.png {cycles,mitsuba}.{exr,png}; do
        cmp "$work/full/$f" "harness/r12/full/$f"
    done
fi
python -B -m harness.r12.review
