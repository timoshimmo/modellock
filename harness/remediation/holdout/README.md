# E09 row 09 · post-freeze QA challenges

An AI reviewer outside the precision implementation authored seven new cases after freezing the proposed comparator. [Tests](test_holdout.py) pin the comparator, original verifier and both Lab 07 snapshots by SHA-256. The expected decisions were specified before running. The reviewer saw the implementation and earlier results. Only the mutations were withheld from development. These are familiar synthetic models.

| Scored dimension and challenge | Cases | Lab 08 | Proposed |
|---|---:|---|---|
| Geometry · reverse object enumeration in each snapshot | 2 | SAME | SAME |
| Geometry · shrink local and world Z scale one binary64 step toward zero on FBX Right and IFC Pendant | 2 | SAME (misses) | CHANGED |
| Geometry · swap the diagonal on a planar IFC face without moving vertices | 1 | CHANGED | CHANGED |
| Camera · advance FBX near plane or horizontal shift one binary64 step | 2 | CHANGED | CHANGED |

Run `python -B -m unittest -v harness.remediation.holdout.test_holdout` from the repository root. Four methods passed, covering all seven cases. Every delivery remained BLOCKED. IFC camera results stayed BLOCKED. The manifest pin is computed locally from each frozen input. No import, rendering, independent custody or human sign-off was exercised.

Keep GEO-QA-102/103 and AUD-C-01 open for qualification. Measure false alarms on separately authored, re-evaluated unchanged controls and missed edits on unseen scenes under preapproved route-specific criteria.
