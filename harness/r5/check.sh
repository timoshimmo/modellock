#!/usr/bin/env bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1
sha256sum --quiet -c harness/r5/evidence.sha256
bash harness/r4/check.sh
for suite in vm geometry publication appearance custody external; do
    python -B -m unittest discover -s "harness/r5/$suite" -q
done
python -B -m harness.r5.geometry.trial | cmp - harness/r5/geometry/evidence.json
python -B harness/r5/publication/trial.py | cmp - harness/r5/publication/evidence.json
python -B harness/r5/custody/seal.py | cmp - harness/r5/custody/evidence.json
python -B harness/r5/external/gpu.py | cmp - harness/r5/external/schedule.csv
for file in trace decisions; do
    python -B harness/r5/external/register.py "$file" | cmp - "harness/r5/external/$file.csv"
done
python -B harness/r5/review.py
