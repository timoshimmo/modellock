# R4 evidence review · 29 December 2026

Scope follows the [plan](../build/stage-0-r4.md) from 607dabd. BIM authoring, IFC observation and rights checks had separate implementers. A separate engineering reviewer challenged the controls against the PRDs and recommended [HOLD](../../docs/stage-0/remediation-r4.md) during the paired repeat. That review covered scope and risks. It does not authenticate the final run or replace Security, QA, Product or Founder decisions.

The reviewer reproduced acceptance of self-consistent placeholder metadata for origin and oracle fields. The corrected checker rejects top-level placeholder strings and missing real origins, including companion files. Six rights test methods include seven such denials and a rehearsal of 36 metadata requests. Only REVIEW_ONLY is possible. Real grants, trusted identities and independent inventories must come from outside this rehearsal. Six custom IFC tests cover repeatability, changed GUIDs, coordinates, scale, orientation and materials. A swapped GUID pair in the native FX02 sidecar was separately rejected.

## Reproduction

Use [the lab preparation instructions](../r4/README.md) for versions, licence sources, input scope and commands. Direct activation in standalone bpy initially accessed add-on preferences too early. Mirroring Blender's restricted registration context allowed the real operators to run. Run A preceded the explicit runtime version guard on its first case. Run B includes it for both. Bootstrap attempts completed exports before the frozen reference existed, so the final comparison initially stopped on missing runs.json. Compared both completed directories after freezing their inventories. Both produced identical source and observation JSON and custom IFC bytes. Recheck variable native GUIDs against the author before comparing observations.

```sh
export ML06_DEPS=/tmp/ml07deps BONSAI_DEPS=/tmp/b4/deps
python -B harness/r4/record.py /tmp/run4a
python -B harness/r4/record.py /tmp/run4b
bash harness/r4/run.sh /tmp/run4c
ML06_DEPS=/tmp/ml07deps R3_NATIVE=1 bash harness/r4/check.sh
/tmp/style07/bin/ruff check harness/r4
git diff --cached --check
```

The final suite runs in a clean staged archive. It includes the [R3 chain](../r3/check.sh), source digests, original programme and ingestion checks, geometry and economic records, Prompt 10 review, prior negative controls and native replays. R4 adds the 12 test methods above and route, evidence and decision joins. Live QEMU commissioning is separate. R3 saved VM evidence is retained. No new independent isolation result.

The private commands in the last two shell blocks of [R3 review](remediation-r3.md) were repeated on a disposable 607dabd archive with comparison output at /tmp/r4pixels. An initial script extraction left Markdown delimiters in the wrapper. Repeated with plain shell commands and fail-fast enabled. Both Chromium viewports passed, 38 reports and two manifests checked, four CPU output comparisons had zero changed RGB channels, the protected plate and observations matched and private authority, publication, isolation, precision and IFC outputs matched. The comparisons assess deterministic replay only. No new GPU, vendor seat, customer corpus or human score.
