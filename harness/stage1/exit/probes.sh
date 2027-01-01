#!/usr/bin/env bash
# A matching observation can confirm an open defect.
set -euo pipefail
for probe in geometry lineage appearance recovery ux; do
    echo "Review probe $probe"
    python -B -m "harness.stage1.exit.$probe"
done
