#!/usr/bin/env bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1
sha256sum --quiet -c harness/r13/evidence.sha256
bash harness/r12/check.sh
export PYTHONPATH="${EXR_DEPS:?OpenEXR 3.3.7 required}"
for suite in native controls lineage; do
    python -B -m unittest discover -s "harness/r13/$suite" -q
done
python -B -m harness.r13.lineage.report | cmp - harness/r13/lineage/evidence.json
python -B -m harness.r13.native.archive
if [[ -n ${R13_RAW:-} ]]; then
    work=$(mktemp -d)
    python -B -m harness.r13.controls.report "${R13_CONTROLS:?}" "$work/controls"
    python -B -m harness.r13.native.report "$R13_RAW" "${R13_PROBES:?}" "$work/native"
    python -B -m harness.r13.native.archive "$R13_RAW" "$R13_PROBES" "$R13_CONTROLS" | cmp - harness/r13/native/readbacks.json.gz
    for d in native controls; do
        for f in evidence.json 420-180.rgb16 840-810.rgb16 1140-360.rgb16; do
            cmp "$work/$d/$f" "harness/r13/$d/$f"
        done
    done
    for f in detail.png raw.png filtered.png comparison.png mitsuba.exr; do
        cmp "$work/native/$f" "harness/r13/native/$f"
    done
fi
python -B -m harness.r13.review
