# MODELLOCK Stage 0 · R7 paired room controls and Prompt 10

**30 December 2026 · HOLD Stage 1. Five bounded passes, zero conditional passes and nine failures.** R07-FBX and R07-IFC have new local evidence. The other 16 cells remain untested. All four Revit requests remain NOT_RUN. No intake, spending, verified delivery or compatibility approval.

Reviewed 7aeaf0e and [R7 engineering evidence](../../harness/code_review/remediation-r7.md) against [Prompt 10](../../prompts/10-stage-0-exit-review.md), Master v1.3 §§6.3, 7 and 15, PRD-003 v1.3 §3 and [original thresholds](exit-review.md). Retain the [R6 findings](remediation-r6.md) where evidence is unchanged. See [approval matrix](../governance/approval-matrix.md) and [blocker review](exit-blockers.md) for required authorities. No signed waiver or human entry decision is recorded.

## Exit matrix

| ID | Result | Evidence and residual risk | Owner and smallest next check |
|---|---|---|---|
| 01 | PASS | [Current register](../../harness/r4/routes.csv) covers nine applications × two formats against the [original slots](route-access.csv). REG-FR-008 / REG-QA-008 | Product to identify licensed operators and approved build ranges. |
| 02 | FAIL | [Ten exports](../../harness/r7/fixtures.csv) from two local campaigns. The [FBX variants](../../harness/r7/fbx/README.md) lose active selection. [IFC](../../harness/r7/ifc/README.md) bakes the hierarchy and omits camera and textures. | BIM to challenge an independently measured complete authoring pair and document each remaining build. |
| 03 | FAIL | [FBX inventories](../../harness/r7/fbx/runs.json) and [IFC records](../../harness/r7/ifc/evidence.json) cover local generated assets. No independently witnessed operator grants or custody. | Licensing and QA to verify the pending [programme A records](../../harness/r6/revit/README.md). |
| 04 | FAIL | [Guest replay](../../harness/r7/vm.json) matched historical R4 controls only. New room workers share the host filesystem. Independent host tests remain pending by direction. SEC-FR-010 / SEC-QA-010 | Security to verify new generation pins, scanner, quotas, concurrent jobs and cleanup under independent administration. |
| 05 | PASS | [ADR-006](../architecture/adr/ADR-006.md) permits provisional investigation. Coordinate and site controls repeated. | Architecture to review independent site landmarks before adoption. |
| 06 | PASS | [R1 baseline](../../harness/remediation/bridge/README.md) and immutable source digests retained. Guest supervisor checked copies after import. | Scene lead to verify recovery from independent sealed storage. |
| 07 | PASS | [Baseline inventory](../../harness/remediation/ifc/README.md) retained. The [new FBX tests](../../harness/r7/fbx/test_roundtrip.py) also check ancestor links and mirrored placements. | Scene and QA to verify full hierarchy against a separately authored source. |
| 08 | PASS | [Scoped tint and rollback](geometry/evidence/lineage.json) and shared-mesh checks remain bounded to lab authority. | QA to witness live authority and a separate shared mesh. |
| 09 | FAIL | [Corner comparisons](../../harness/r7/assurance/evidence.json) report nonzero differences for every solid. Negative cases include overlaps, reversals, omitted children and nonfinite data. The FBX view still drifts. GEO-FR-004 / GEO-QA-004 | Geometry, QA and Product to evaluate blinded mutations with independent route-specific conversion records and reviewed tolerances. |
| 10 | FAIL | [Interrupted worker](../../harness/r7/assurance/receipt.json) rejected stale or altered responses on a staged render. Local diagnostic only. No distributed commit or publication guarantee. RND-FR-008 / RND-QA-008 | Platform to interrupt the live verifier across independent identities on both sides of commit, including revocation. |
| 11 | FAIL | [Paired CPU plate](../../harness/r7/render/pair.png) repeated from exact imported IFC triangles with authored camera and look. Bench detail is dark. Noise, highlight clipping, light calibration, view custody and human scoring remain open. | Rendering to measure an approved lighting reference, retain a verified imported view and run two blinded reviews. |
| 12 | FAIL | [Offline schedule and accounting](../../harness/r5/external/gpu.py) tested retries, caps and reconciliation. No GPU trial, invoice, operational tail or measured cost. | Finance and SRE to authorize one capped cold/warm pair plus cancellation with independently witnessed shutdown. |
| 13 | FAIL | [Decision queue](../../harness/r5/external/decisions.csv) records 182 unresolved items including all six Critical findings. No signatures or waivers. | Product Owner to route AUD-C-01 through AUD-C-06 to the listed authorities with evidence and conditions. |
| 14 | FAIL | [Comparison and receipt](../../harness/r7/assurance/README.md) bind input digests to a private plate. The [171 planned rows](../../harness/r5/external/trace.csv) lack complete independently signed assertion histories. VER-FR-009 / VER-QA-009 | QA to replay successful and denied signed runs both ways across the controlled store. |

## Disposition

G0 needs licensed coverage and independent isolation. G1 needs controlled precision and delivery across separately managed services. G2 needs calibrated appearance, scored images and actual GPU economics. The [external programme](external-validation-r5.md) remains pending. Preserve the original thresholds and register. On drift stop the affected path, keep outputs private and retain the prior evidence for investigation.

The [design](../../harness/r6/oracle/README.md) is shared across the new trials. Each tool authored a separate local instance. No Revit operator, commercial export, independent security validation or customer project was involved.
