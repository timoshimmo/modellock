#!/usr/bin/env bash
# Run from the repository root, with ML06_DEPS set to the locked Lab06 directory.
set -euo pipefail
sha256sum --quiet -c harness/r2/evidence.sha256
bash harness/remediation/check.sh
for suite in harness/r2 harness/r2/calibration harness/r2/authority; do
    python -B -m unittest discover -s "$suite" -q
done
python -B harness/r2/review.py
