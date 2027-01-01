#!/usr/bin/env bash
# Execute the former grammar against its own stores and the same frozen trial.
set -euo pipefail
export OPENBLAS_NUM_THREADS=1
prior=$(mktemp -d)
git archive 7101ecaa3f42709b5550bdf2b3fe60ccab3a6f2f | tar -x -C "$prior"
mkdir -p "$prior/harness/stage1/r5"
cp -r harness/stage1/r5/blind "$prior/harness/stage1/r5/"
cd "$prior"
sha256sum --quiet -c harness/stage1/r4/evidence.sha256
python -B -m harness.stage1.replay harness/stage1/r3/run
python -B -m harness.stage1.replay harness/stage1/r4/run
python -B -m harness.stage1.r4.language.run | cmp - harness/stage1/r4/language/metrics.json
python -B -m harness.stage1.r5.blind.run | cmp - harness/stage1/r5/blind/baseline.json
echo "R4 archive matched. Prior language and paired blind baseline reproduced."
