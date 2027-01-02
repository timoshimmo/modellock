#!/usr/bin/env bash
# Execute the former grammar against its own stores and the same frozen trial.
set -euo pipefail
export OPENBLAS_NUM_THREADS=1
prior=$(mktemp -d)
git archive bb6e7e4d3b9f27312085a1015e806df4ee978f97 | tar -x -C "$prior"
mkdir -p "$prior/harness/stage1/r6"
cp -r harness/stage1/r6/blind "$prior/harness/stage1/r6/"
cd "$prior"
sha256sum --quiet -c harness/stage1/r5/evidence.sha256
python -B -m harness.stage1.replay harness/stage1/r5/run
python -B -m harness.stage1.r5.blind.run | cmp - harness/stage1/r5/blind/metrics.json
python -B -m harness.stage1.r6.blind.run | cmp - harness/stage1/r6/blind/baseline.json
echo "R5 archive matched. Prior language and paired blind baseline reproduced."
