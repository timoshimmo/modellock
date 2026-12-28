# E09 · Replay index and QA disposition

28 December 2026, base 5a28c45. [Decision matrix](../../docs/stage-0/exit-review.md) and [blocker review](../../docs/stage-0/exit-blockers.md). AI reviewers applied architecture, rendering/GPU, BIM, security, scene, geometry, QA and Product Owner briefs. Contributors to earlier controls declared their roles in the replay notes. A separate read-only QA reviewer checked cross-run identity, blocked outcomes and pairing. This supplies an engineering challenge only. Neither independent human attestation nor a rebuilt and attested clean worker image was available.

## Trace and replay

[Planning coverage](../../docs/stage-0/coverage.csv) resolves 101 unique requirement IDs and 134 test IDs across 171 rows. There are 107 explicit pairs, 48 scenario-only rows and 16 requirement-only rows. The latter two sets lack a paired assertion in this index. The mapping below points to related exercises. Product-level acceptance remains unverified. SCN-QA-105 is in the [test inventory](../../docs/requirements/test-inventory.csv) and was exercised outside the frozen plan. No source requirement, approval or blocker status changed.

| Replay and exit rows | PRD anchors | Observation and record |
|---|---|---|
| E01–03 · 01–04 | REG-FR-008/011, REG-QA-101, ING-QA-104, SEC-FR-010 | [Fresh ingestion](exit-ingestion.md) reproduced the 69/69 standalone IFC and 180/192 Blender FBX comparisons, including the missing texture case. Five regression checks also passed on the regenerated summary. |
| E04–05 · 05–08 | SCN-FR-001/002/010, GEO-FR-001 through 004, GEO-QA-101/104 | [Scene and manifest replay](exit-geometry.md) matched normalized inventories and restored overlay state. |
| E06 · 09–10 | GEO-QA-102/103, RND-FR-008 | [Geometry controls](../../docs/stage-0/geometry/evidence/summary.json) matched 38 expected verdicts. All 38 deliveries stayed blocked. Separate sensitivity probes still missed edits. |
| E07 · 10–11 | MAT-QA-101, RND-QA-101/105 | [Four repeats](../lab10/replay.json) of FX02 seed 101 matched input, worker and diagnostic records. [Decoded samples](../lab10/pixels.json) matched exactly. Mitsuba output bytes repeated. Cycles header differences concerned date and timings. All four lack full verification. |
| E08 · 12 | RND-QA-102/103/104, BILL-FR-009 | [Simulation](../../docs/stage-0/rendering/operations.json) reproduced byte for byte, including 12 traces and 22 cost cases. GPU NOT_RUN. No throughput inference from shared-host replay. |
| E09 · 13–14 | NFR-003/008/010/011, REG-QA-103, VER-QA-101 | [Evidence hashes](../lab10/evidence.sha256) cover the selected repository records. Product assertion attestations, controlled storage generations and approval signatures remain absent. |

**Identity finding.** Both Labs 07 and 08 use trial-01. FBX source digests begin 538226e6 and ba50e939 respectively. All ten occurrence IDs differ. Source IDs, kinds, parent relationships and local/world transforms agree after normalization. IFC source bytes and six normalized records agree. Bind future evidence by campaign, attempt, source and baseline digests. Never transfer approval by label. The [checker](../lab10/check.py) confirms this distinction. The repository checksum list detects drift against this revision. It cannot replace signed custody or regenerate missing private outputs.

## Commands

A clean git archive of the base at /tmp/e09base passed the following checks. Browser capture writes to the disposable archive. See the two specialist notes above for additional fresh-generation commands. Use the pinned [Lab 09 environment](prompt-09.md) for rendering. Private scratch paths below are specific to this review.

```sh
python -B harness/code_review/check_prompt_05.py
python -B harness/code_review/check_prompt_06.py
for lab in 07 08 09; do python -B -m unittest discover -s harness/lab$lab -q; done
python -B harness/lab08/check.py docs/stage-0/geometry/evidence
python -B harness/lab09/operations.py | cmp - docs/stage-0/rendering/operations.json
grep -E '^[a-f0-9]{64} ' docs/product-source/SHA256-MANIFEST.md | sha256sum -c -
python -B harness/lab07/browser.py
```

Planning checks passed, including 19 source records. All 18 manifest digests passed. Regression totals were 5 ingestion, 14 scene, 26 geometry and 16 rendering checks. Evidence validation covered two manifests, 38 reports, rollback and evaluation. Chromium 156.0.8078.79 passed the 390 × 844 and 1440 × 900 inspector checks.

The following ran from the review checkout. For a new comparison use a fresh empty path and separate copy of the replay files. The pixel comparison requires both original and repeated private EXRs matching the recorded hashes. Neither set is distributed here. Without them use the repository checker for record consistency only.

```sh
MI_DEPS=/tmp/deps09 PYTHONPATH=/tmp/exr09 python -B harness/lab10/replay.py /tmp/exit10render > harness/lab10/replay.json
PYTHONPATH=/tmp/exr09 python -B harness/lab10/compare.py /tmp/bench09b /tmp/exit10render > harness/lab10/pixels.json
/tmp/style07/bin/ruff check harness/lab10
python -B harness/lab10/check.py
sha256sum -c harness/lab10/evidence.sha256
git diff --cached --check
```

The initial checker rejected the pre-review BLOCKED template. After recording the matrix use the committed index for verification. The one-time --index option creates a new checksum file only when absent. Consistency checks passing confirms the HOLD packet. It cannot authorize promotion.
