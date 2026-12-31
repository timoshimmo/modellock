#!/usr/bin/env bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1
sha256sum --quiet -c harness/stage1/evidence.sha256
sha256sum --quiet -c harness/r13/evidence.sha256
grep -E '^[a-f0-9]{64} ' docs/product-source/SHA256-MANIFEST.md | sha256sum --quiet -c -
for suite in tests importer render; do
    python -B -m unittest discover -s "prototype/$suite" -v
done
python -B -m harness.stage1.replay harness/stage1/evidence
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
if pixels(sys.argv[1]) != expected:
    raise ValueError("preview pixels changed")
print("Decoded RGB matched",expected)
PY
