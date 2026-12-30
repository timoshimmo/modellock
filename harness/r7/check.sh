#!/usr/bin/env bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1
sha256sum --quiet -c harness/r7/evidence.sha256
bash harness/r6/check.sh
for suite in fbx ifc render assurance; do
    python -B -m unittest discover -s "harness/r7/$suite" -q
done
python -B harness/r7/assurance/compare.py | cmp - harness/r7/assurance/evidence.json
timeout 90 python -B harness/r7/assurance/receipt.py | cmp - harness/r7/assurance/receipt.json
python -B harness/r7/review.py
