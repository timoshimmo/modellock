#!/usr/bin/env bash
# Reconcile the earlier holds without re-provisioning external systems.
set -euo pipefail
export OPENBLAS_NUM_THREADS=1
: "${ML06_DEPS:?Set ML06_DEPS to the pinned Lab 06 dependencies}"
export ML06_DEPS
python -B harness/code_review/check_prompt_05.py
python -B harness/code_review/check_prompt_06.py
for stage in 07 08 09; do
    echo "Lab $stage"
    python -B -m unittest discover -s "harness/lab$stage" -q
done
python -B harness/lab10/check.py
sha256sum --quiet -c harness/lab10/evidence.sha256
for i in {2..13}; do sha256sum --quiet -c "harness/r$i/evidence.sha256"; done
echo "Lab 10 and R2 through R13 manifests matched"
python -B -m harness.r13.review
