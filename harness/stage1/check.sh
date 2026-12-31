#!/usr/bin/env bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1
sha256sum --quiet -c harness/stage1/ai/evidence.sha256
# Prompt 11 remains independently reproducible at 0bd8687.
grep '  harness/stage1/evidence/' harness/stage1/evidence.sha256 | sha256sum --quiet -c -
python -B -m harness.stage1.ai.eval.run | cmp - harness/stage1/ai/eval/metrics.json
sha256sum --quiet -c harness/r13/evidence.sha256
grep -E '^[a-f0-9]{64} ' docs/product-source/SHA256-MANIFEST.md | sha256sum --quiet -c -
for suite in tests importer render; do
    python -B -m unittest discover -s "prototype/$suite" -v
done
python -B -m harness.stage1.replay harness/stage1/ai/evidence
scratch=$(mktemp -d)
python -B -m harness.stage1.browser "$scratch/run"
python -B -m harness.stage1.replay "$scratch/run"
python -B - "$scratch/run/still.png" <<'PY'
from hashlib import sha256
import sys
from PIL import Image
def pixels(path):
    with Image.open(path) as im:
        if im.mode != 'RGB' or im.size != (800,450):
            raise ValueError("preview format changed")
        return sha256(im.tobytes()).hexdigest()
expected=pixels("harness/stage1/evidence/still.png")
if pixels("harness/stage1/ai/evidence/still.png") != expected or pixels(sys.argv[1]) != expected:
    raise ValueError("preview pixels changed")
print("Decoded RGB matched",expected)
PY
