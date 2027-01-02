#!/usr/bin/env bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1
sha256sum --quiet -c harness/stage1/r6/evidence.sha256
sha256sum --quiet -c harness/stage1/r6/blind/freeze.sha256
grep -E '  harness/stage1/r5/(run/|ai/|blind/|blank.json|trust/)' harness/stage1/r5/evidence.sha256 | sha256sum --quiet -c -
grep -E '  harness/stage1/r4/(run/|language/(frozen.csv|metrics.json)|blank.json|trust/(digest.txt|evidence.json))' harness/stage1/r4/evidence.sha256 | sha256sum --quiet -c -
grep -E '  harness/stage1/r3/(run/|ai/|blank.json|custody/digest.txt|queue/metrics.json)' harness/stage1/r3/evidence.sha256 | sha256sum --quiet -c -
grep -E '  harness/stage1/r2/(run/|ai/(cases.csv|metrics.json)|external/blank.json|assets/summary.json)' harness/stage1/r2/evidence.sha256 | sha256sum --quiet -c -
grep '  harness/stage1/r1/run/' harness/stage1/r1/evidence.sha256 | sha256sum --quiet -c -
# The earlier reports and fault probes refer to their own historical code.
grep '  harness/stage1/stills/evidence/' harness/stage1/stills/evidence.sha256 | sha256sum --quiet -c -
sha256sum --quiet -c harness/stage1/exit/evidence.sha256
# Prompt 12 is pinned to 05ba752.
grep '  harness/stage1/ai/evidence/' harness/stage1/ai/evidence.sha256 | sha256sum --quiet -c -
# Prompt 11 remains independently reproducible at 0bd8687.
grep '  harness/stage1/evidence/' harness/stage1/evidence.sha256 | sha256sum --quiet -c -
python -B -m harness.stage1.ai.eval.run | cmp - harness/stage1/r6/ai/original.json
sha256sum --quiet -c harness/r13/evidence.sha256
grep -E '^[a-f0-9]{64} ' docs/product-source/SHA256-MANIFEST.md | sha256sum --quiet -c -
for suite in tests importer render; do
    python -B -m unittest discover -s "prototype/$suite" -v
done
python -B -m harness.stage1.r2.ai.run | cmp - harness/stage1/r6/ai/service.json
python -B -m unittest -v harness.stage1.r2.ai.test_service harness.stage1.r2.assets.test_assets harness.stage1.r2.external.test_readiness
python -B -m unittest discover -s harness/r6/revit -v
python -B -m unittest discover -s harness/r5/external -v
export ML_CUSTODY_RUN=harness/stage1/r6/run
export ML_TRUST_REVISION=r6
python -B -m unittest -v harness.stage1.r3.bim.test_nested harness.stage1.r3.queue.test_lease harness.stage1.r3.custody.test_receipt
python -B -m harness.stage1.r3.queue.rehearse | cmp - harness/stage1/r3/queue/metrics.json
python -B -m harness.stage1.r3.custody harness/stage1/r6/run --expected "$(cat harness/stage1/r6/trust/digest.txt)"
python -B -m harness.stage1.replay harness/stage1/r6/run
python -B -m unittest -v harness.stage1.r4.language.test_language harness.stage1.r4.oracle.test_oracle harness.stage1.r4.trust.test_ledger harness.stage1.r5.blind.test_blind harness.stage1.r6.blind.test_blind
python -B -m harness.stage1.r4.language.run | cmp - harness/stage1/r6/ai/seen.json
python -B -m harness.stage1.r5.blind.run | cmp - harness/stage1/r6/ai/r5.json
python -B -m harness.stage1.r6.blind.run | cmp - harness/stage1/r6/blind/metrics.json
python -B -m harness.stage1.r4.trust | cmp - harness/stage1/r6/trust/evidence.json
python -B -m harness.stage1.r4.oracle harness/stage1/r6/run
scratch=$(mktemp -d)
python -B -m harness.stage1.browser "$scratch/run"
python -B -m harness.stage1.replay "$scratch/run"
python -B - "$scratch/run" <<'PY'
from hashlib import sha256
from pathlib import Path
import sys
from PIL import Image
def pixels(path, size):
    with Image.open(path) as im:
        if im.mode != 'RGB' or im.size != size:
            raise ValueError("still format changed")
        return sha256(im.tobytes()).hexdigest()
for name,size in [("still.png",(800,450)),("detail-still.png",(1280,720))]:
    paths=[Path("harness/stage1/stills/evidence"),Path("harness/stage1/exit/run"),Path("harness/stage1/r1/run"),Path("harness/stage1/r2/run"),Path("harness/stage1/r3/run"),Path("harness/stage1/r4/run"),Path("harness/stage1/r5/run"),Path("harness/stage1/r6/run"), Path(sys.argv[1])]
    if name=="still.png":
        paths.extend([Path("harness/stage1/evidence"),Path("harness/stage1/ai/evidence")])
    hashes={pixels(path / name,size) for path in paths}
    if len(hashes)!=1:
        raise ValueError(f"{name} pixels changed")
    print(name,"decoded RGB matched",hashes.pop())
PY
python -B -m harness.stage1.recovery
python -B -m harness.stage1.r1.geometry "$scratch/run"
python -B -m harness.stage1.r1.ux "$scratch/run"
python -B -m harness.stage1.r4.ux "$scratch/run"
python -B -m harness.stage1.r4.oracle "$scratch/run"
python -B -m harness.stage1.r5.ux "$scratch/run"
python -B -m harness.stage1.r6.ux "$scratch/run"
python -B -m harness.stage1.r6.check
