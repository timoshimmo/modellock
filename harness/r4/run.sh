#!/usr/bin/env bash
# Generated controls only. Never point this at an existing model directory.
set -euo pipefail
root=$PWD
lab=$root/harness/r4
work=$1
[[ $work == /* ]]
mkdir -m700 "$work"
export HOME=$work OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONNOUSERSITE=1
worker=$root/harness/lab06/worker.py
# Keep the same seccomp and resource limits except registration CPU for bpy.
sed 's/RLIMIT_CPU, 30/RLIMIT_CPU, 120/' "$worker" > "$work/register.py"
for fixture in FX01 FX02; do
    mkdir "$work/$fixture"
    cd "$work/$fixture"
    timeout 90 python -IS "$worker" /usr/bin/blender -b --factory-startup --disable-autoexec -t 1 --python-exit-code 1 -P "$lab/blender/author.py" -- "$fixture"
    sha256sum model.blend model.fbx source.json fbx.json > ../inputs
    PYTHONPATH="${ML06_DEPS:?}" timeout 90 python -IS "$worker" "$(which python)" -BS "$lab/ifc/convert.py"
    PYTHONPATH="${BONSAI_DEPS:?}" timeout 210 python -IS "$work/register.py" /usr/bin/python3 -B "$lab/bonsai/export.py"
    sha256sum native.ifc ids.json >> ../inputs
    PYTHONPATH="$ML06_DEPS" timeout 90 python -IS "$worker" "$(which python)" -BS "$lab/ifc/read_bonsai.py"
    sha256sum -c ../inputs
done
cd "$root"
python -B "$lab/record.py" "$work" > "$work/record.json"
