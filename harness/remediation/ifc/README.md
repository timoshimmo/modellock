# E09 row 07 · IFC4 author inventory

At baseline `ebdcd6d`, a fresh restricted export and repeat import of the synthetic FX02 control reproduced the complete [Lab 08 manifest](../../../docs/stage-0/geometry/evidence/ifc.manifest.json) as parsed JSON. [Evidence](evidence.json) records the six authored occurrences, the source and archived file hashes, and the successful and rejected joins. This supplements the [original review](../../code_review/exit-geometry.md) for GEO-FR-003 and GEO-FR-004. It leaves the historical exit decision intact.

## Author facts and independence

The [oracle](oracle.py) uses the [authoring recipe](../../lab06/ifc.py) and the fixed STEP records identified by the source digest. It contains no import observations, placement helper or manifest lookup in the expected-value construction. It independently derives IFC GlobalIds from the fixture's UUID names and the IFC alphabet. The documented occurrence key joins by source digest and GlobalId, independent of row order. Both local and world poses are specified directly, in metres with right-handed Z up. The projection assigns identity to the project frame. This is a convention for the unplaced project and coincides with the authored world coordinate system.

| Source | Parent evidence | Placement evidence |
|---|---|---|
| #9 FX02 | Root | #7 context and #6 identity |
| #11 House | #16 aggregates under #9 | #10 at world origin |
| #15 Level 01 | #17 aggregates under #11 | #12–14 translate by (3, 5, 1) |
| #30 Bench A | #54 contains under #15 | #26–28 at storey origin |
| #39 Bench B | #54 contains under #15 | #35–37 add two metres east and rotate local X north |
| #53 Pendant | #54 contains under #15 | #49–51 add one metre east and two up |

The shared 1.2 × 0.5 × 0.8 m solid and 0.2 × 0.2 × 0.1 m fixture give independent world bounds. These exact comparisons apply only to these axis-aligned controls. Removing the storey failed membership. Reparenting it directly to the project retained both transforms yet failed the parent test. Separate one-metre perturbations to the building local X and Bench B world Y failed their respective checks.

## Repeat

From the checkout root with the existing pinned Lab 06 worker dependencies and Lab 08 host environment:

```sh
python -B -m unittest discover -s harness/remediation/ifc
ML06_DEPS=/tmp/ml07deps python -B harness/remediation/ifc/replay.py > /tmp/ifc-replay.json
cmp /tmp/ifc-replay.json harness/remediation/ifc/evidence.json
```

The expected facts are independent of the adapter calculation. The AI reviewer previously worked on the synthetic IFC generator, so this is neither a blind challenge nor independent human sign-off. It supplies no vendor-route evidence, photometric or camera check, signature, threshold approval or release authority. Request a separate BIM and QA witness for generalisation.
