#!/usr/bin/env bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1
sha256sum --quiet -c harness/r6/evidence.sha256
bash harness/r5/check.sh
for suite in revit oracle fence; do
    python -B -m unittest discover -s "harness/r6/$suite" -q
done
python -B harness/r6/revit/preflight.py | cmp - harness/r6/revit/evidence.json
python -B harness/r6/oracle/controls.py | cmp - harness/r6/oracle/evidence.json
python -B harness/r6/fence/trial.py | cmp - harness/r6/fence/evidence.json
python -B -m harness.r6.review
