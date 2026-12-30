#!/usr/bin/env bash
set -euo pipefail
root=$PWD
work=$1
[[ $work == /* ]]
export HOME="$work" OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONNOUSERSITE=1
for case in FX01 FX02; do
    cd "$work/$case"
    sha256sum -c inputs
    PYTHONPATH="${ML06_DEPS:?}" timeout 120 python -IS "$root/harness/lab06/worker.py" "$(which python)" -BS "$root/harness/r7/ifc/read.py" "$case"
    sha256sum -c inputs
done
