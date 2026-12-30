#!/usr/bin/env bash
# Run at repo root. Private directory must not already exist.
set -euo pipefail
work=$1
[[ $work == /* ]]
mkdir -m700 "$work"
lab=$PWD/harness/r7/ifc
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONNOUSERSITE=1
sed 's/RLIMIT_CPU, 30/RLIMIT_CPU, 120/' harness/lab06/worker.py > "$work/register.py"
for case in FX01 FX02; do
    mkdir "$work/$case"
    cd "$work/$case"
    HOME="$PWD" PYTHONPATH="${BONSAI_DEPS:?}" timeout 240 python -IS "$work/register.py" /usr/bin/python3 -B "$lab/export.py" "$case"
    sha256sum native.ifc ids.json > inputs
done
