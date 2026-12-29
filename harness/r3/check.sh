#!/usr/bin/env bash
set -euo pipefail
sha256sum --quiet -c harness/r3/evidence.sha256
bash harness/r2/check.sh
export OPENBLAS_NUM_THREADS=1
for suite in geometry publication importers vm; do
    python -B -m unittest discover -s "harness/r3/$suite" -q
done
python -B -m harness.r3.geometry.trial | cmp - harness/r3/geometry/evidence.json
python -B harness/r3/review.py
