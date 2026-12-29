# R3 · E09 row 09 · Conversion provenance trial

**Qualification remains FAIL. Delivery BLOCKED.** GEO-FR-005/010/011/012, GEO-QA-102/103, AUD-C-01. This diagnostic investigates the [R2 calibration](../../r2/calibration/README.md) false alarms under a new assumption. A trusted producer can record which conversion it ran and retain an independent record of the output before downstream operations.

## Method

[Trial](trial.py) verifies pinned R1 and R2 files and reproduces the original R2 findings. A new synthetic producer replays the same integer designs and records the manifest, attempt, recipe hash, generator, conversion method, converted scene digest, downstream step flag and final digest. These receipts are newly simulated. No historical receipt was recovered. The controller supplies a separate expected digest and attempt. Only after diagnosis does the scorer join to expected labels by candidate digest.

The diagnostic keeps the raw R1 decision and runs the same comparator against a temporary reference rebuilt from the integer design using the recorded arithmetic. Neither stored baseline nor thresholds change. Either comparator blocking a dimension preserves that block. A conversion can explain a raw change only when its complete regenerated candidate matches exactly and no downstream step was recorded. Differences from the regenerated reference expose post-conversion changes. Mixed cases with raw-only changes stay blocked. A recorded step with no observable effect also blocks. There is no search for a conversion that happens to match.

## [Results](evidence.json)

Three models × two mocked profile selectors × seven candidates reproduce all 42 R2 candidate hashes. Of 60 scored dimensions, 36 unchanged controls stayed SAME including 12 geometry and six camera controls previously flagged. All 12 deliberate geometry and six camera edits were CHANGED. Six incomplete shells stayed BLOCKED. R2's exact-snapshot alarms remain visible alongside the new author-intent diagnostic.

Across six batches, 54 challenges blocked both dimensions for missing, swapped, stale, modified, ambiguous or inconsistent evidence. Six additional recorded near-plane edits after multiplication were CHANGED with geometry BLOCKED. The earlier 43 mm ambiguity persists in the optical field alone. No inference from its magnitude distinguishes intent.

## Reproduction and limits

From the repository root in the [Lab 08 environment](../../code_review/prompt-08.md) run

```sh
python -B -m unittest discover -s harness/r3/geometry
python -B -m harness.r3.geometry.trial
```

Four tests and Ruff passed. Only these synthetic producer paths are covered. Repeated mocked selectors are correlated. The same process creates and verifies receipts using shared generator code. A local digest gives no authentication, independent custody or protection from a dishonest producer. There is no real import or final render. Geometry, Security, QA and Product still need independently retained and authenticated execution records, blinded route-specific trials, approved equivalence semantics and error budgets before relying on this approach. Missing evidence must keep delivery blocked.
