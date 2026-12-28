# E09 row 09 · Same-baseline precision replay

**Proposed lab diagnostic only.** Scope is SCN-FR-010, GEO-FR-005/010/011/012, GEO-QA-102/103 and AUD-C-01. All output delivery stays BLOCKED. Import fidelity and final-render comparison are NOT_RUN. This change does not modify the lab08 profile, the original reports or the Stage 1 decision.

## Method

[replay.py](replay.py) requires a pinned manifest digest, runs the existing integrity, approval, mapping, topology and evidence checks, then challenges every geometry or camera SAME result with exact numeric comparison of stored local and world matrices, vertex arrays and camera parameters by ID. Numeric signed zeros are equal. Basis reflection and proven vertex permutations use the existing deterministic normalization. An existing CHANGED or BLOCKED result cannot become SAME. The trial profile digest includes the original route profile and this extra policy. No profile signature or production approval is claimed.

The first version compared an equivalent millimetre representation after dividing by 1000. One local transform in M03 rounded differently, producing a false alarm. The revised check compares in received units by multiplying the frozen metre reference by 1000 once. This preserves the deliberate conversion control and detects a neighbouring representable millimetre value. No threshold was enlarged. The candidate units must already pass the original normalization gate.

## Observations

[Evidence](evidence.json) records old and new results. Candidate digests, original decision labels and prior reports are checked against the retained campaign. The additional controls use the same synthetic source lineage. They are engineering challenges, not independent blind validation.

| Inputs | Original diagnostic | Proposed additional check |
|---|---|---|
| 33 FBX and 5 IFC cases | 38 matched | Same 38 matched including blocked dimensions and approved appearance change |
| 16 original linear and translation probes | Six intentional changes missed, four zeros unchanged | 12 changes detected, four zeros unchanged |
| Eight next-representable vertex and placement edits plus one millimetre edit | Nine missed | Nine detected |
| Ten FBX camera edits, including shift, sensor width, clip, lens and position | Ten detected | Ten detected |
| Two signed-zero controls and four missing-evidence controls | Two unchanged and four blocked | Same |

Across 41 probes the scored dimension had 31 intentional edits, six unchanged controls and four unknowns. All 15 divergences were geometry SAME to CHANGED. Neither route produced a false alarm on these six negative controls. The IFC fixture has no camera. A repeat on a new synthetic capture produced identical per-ID labels and decisions. Counts do not include repeats.

## Reproduce

Run from the repository root using the [lab08 environment](../../code_review/prompt-08.md). The first command exercises the checked-in lab07 fixtures and evidence without private inputs. For an independent capture generate the private and evidence folders using the lab08 commands, keeping the output folder named evidence.

```sh
python -B -m unittest harness.remediation.precision.test_precision
python -B harness/remediation/precision/replay.py "$base/private" "$base/evidence" > "$base/precision.json"
```

Recorded invocation used /tmp/ml08archive and docs/stage-0/geometry/evidence. Fresh replay used /tmp/tmp.cNUQnIVEjK/private and its sibling evidence directory. Scratch paths are temporary. Four tests passed. Ruff checks passed. A new export may change FBX bytes and derived IDs. Compare source-scoped decisions, not unrelated raw digests.

**Remaining risk.** Exact comparison can alarm on harmless evaluated floating-point variation. No stored-data method can recover a change rounded away before capture. Synthetic camera edits test retained fields only. Require an independent unseen corpus, measured unchanged noise, approved error budgets and signed route-specific review by Geometry Engineering, QA and Product before qualification. Keep the original observed misses visible during review.
