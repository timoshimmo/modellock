#!/usr/bin/env bash
# From repo root, with ML06_DEPS pointing to the pinned Lab06 wheels.
set -euo pipefail
: "${ML06_DEPS:?Set ML06_DEPS to the private Lab06 dependencies directory}"
grep -E '^[a-f0-9]{64} ' docs/product-source/SHA256-MANIFEST.md | sha256sum --quiet -c -
python -B harness/code_review/check_prompt_05.py
python -B harness/code_review/check_prompt_06.py
for lab in 07 08 09; do
    python -B -m unittest discover -s "harness/lab$lab" -q
done
python -B harness/lab08/check.py docs/stage-0/geometry/evidence
python -B harness/lab09/operations.py | cmp - docs/stage-0/rendering/operations.json
python -B harness/lab10/check.py
sha256sum --quiet -c harness/lab10/evidence.sha256
for suite in camera ifc isolation precision holdout bridge; do
    echo "R1 $suite"
    python -B -m unittest discover -s "harness/remediation/$suite" -q
done
sha256sum --quiet -c harness/remediation/evidence.sha256
python -B harness/remediation/review.py
