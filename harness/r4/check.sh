#!/usr/bin/env bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1
sha256sum --quiet -c harness/r4/evidence.sha256
bash harness/r3/check.sh
python -B -m unittest discover -s harness/r4/rights -q
PYTHONPATH="$ML06_DEPS" python -IS harness/lab06/worker.py "$(which python)" -BS "$PWD/harness/r4/ifc/test_convert.py" -q
python -B harness/r4/review.py
