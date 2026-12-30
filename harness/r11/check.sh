#!/usr/bin/env bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1
sha256sum --quiet -c harness/r11/evidence.sha256
bash harness/r10/check.sh
for suite in camera textures reuse blind preview; do
    python -B -m unittest discover -s "harness/r11/$suite" -q
done
python -B -m harness.r11.blind.packet | cmp - harness/r11/blind/evidence.json
python -B -m harness.r11.camera.replay | cmp - harness/r11/camera/evidence.json
if [[ -n ${MI_DEPS:-} ]]; then
    for suite in textures reuse; do
        PYTHONPATH="${EXR_DEPS:?}" python -B -m "harness.r11.$suite.trial" | cmp - "harness/r11/$suite/evidence.json"
    done
fi
if [[ -n ${R11_RAW:-} ]]; then
    out=$(mktemp -d)/results
    PYTHONPATH="${EXR_DEPS:?}" python -B -m harness.r11.preview.report "${R10_RAW:?}" "$R11_RAW" "$out"
    for file in pooled.png reference.png evidence.json; do
        cmp "$out/$file" "harness/r11/preview/$file"
    done
fi
python -B -m harness.r11.review
