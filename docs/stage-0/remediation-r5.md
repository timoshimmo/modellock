# MODELLOCK Stage 0 · R5 engineering remediation and Prompt 10

**30 December 2026 · HOLD Stage 1. Five bounded passes, zero conditional passes and nine failures.** The new local proofs reduce uncertainty around importer isolation, calibration, private storage and appearance. They confer no clearance for customer intake, compatibility publication, verified delivery or spending.

Reviewed c95c785 and the [R5 evidence review](../../harness/code_review/remediation-r5.md) against [Prompt 10](../../prompts/10-stage-0-exit-review.md), Master v1.3 §§6.3, 7 and 15, A13.8 and the [original criterion thresholds and PRD references](exit-review.md). Retain the [R4 decision](remediation-r4.md) where unchanged. Missing essential evidence is a failure. No signed conditional waiver or human exit approval was found. Approvers follow the [approval matrix](../governance/approval-matrix.md) and [blocker review](exit-blockers.md).

## Exit matrix

| ID | Result | Evidence and residual risk | Owner and smallest next check |
|---|---|---|---|
| 01 | PASS | [Current register](../../harness/r4/routes.csv) covers nine applications × two formats against the [original slots](route-access.csv). REG-FR-008 / REG-QA-008 | Product to identify licensed operators and approved build ranges. |
| 02 | FAIL | [Route replay](../../harness/r4/fixtures.csv) reproduced two partial Blender cells across three paths. Sixteen cells remain NOT_RUN. No independently witnessed complete pair. | BIM to capture a licensed Revit pair, then repeat per available path or document version-specific unavailability. |
| 03 | FAIL | [Rehearsal](../../harness/r5/custody/README.md) links generated sources to a private report. Rights, operator identity and retention enforcement lack independent proof. | Licensing and QA to countersign one complete operator packet and check expiry against the restricted store. |
| 04 | FAIL | [Two local VMs](../../harness/r5/vm/evidence.json) imported R4 FX02 concurrently and denied sibling, input-write and network probes. Independent administration, aggregate limits and scanner validation remain pending. SEC-FR-010 / SEC-QA-010 | Security to witness controlled denials, interruption and teardown under separate administration when authorized. |
| 05 | PASS | [ADR-006](../architecture/adr/ADR-006.md) permits provisional investigation. Coordinate and site controls repeated. | Architecture to review independent site landmarks before adoption. |
| 06 | PASS | [R1 baseline](../../harness/remediation/bridge/README.md) and immutable source digests retained. Guest supervisor checked copies after import. | Scene lead to verify recovery from independent sealed storage. |
| 07 | PASS | [IFC source inventory](../../harness/remediation/ifc/README.md) and FBX occurrence checks retained. Six IFC identities and ten FBX objects observed. | Geometry to repeat the ancestor challenge on a separately authored model. |
| 08 | PASS | [Scoped tint and rollback](geometry/evidence/lineage.json) and shared-mesh checks remain bounded to lab authority. | QA to witness live authority and a separate shared mesh. |
| 09 | FAIL | [Signed conversion rehearsal](../../harness/r5/geometry/README.md) detected 18 geometry and 27 camera edits in 72 synthetic snapshots. Nine results per dimension withheld. Raw R4 geometry changed and camera is blocked. GEO-FR-004 / GEO-QA-004 | Geometry, QA and Product to challenge actual signed exporter histories against blinded labels and agree tolerances. |
| 10 | FAIL | [Separate processes](../../harness/r5/publication/README.md) rejected stale reads and writes after confirmed revocation. A shared administrator, pre-confirmation window and fixed report leave distributed delivery unproved. RND-FR-008 / RND-QA-008 | Platform to partition independent services before acknowledgement and prove no stale delivery on real job outputs. |
| 11 | FAIL | [Paired CPU trial](../../harness/r5/appearance/README.md) matched the proposed view, geometry and shader subset on both engines. Screen cropped, speckles visible, mapping pending and no blind scoring. | Rendering to validate broader materials and approved camera transfer, then obtain two architectural reviews. |
| 12 | FAIL | [Offline schedule and accounting](../../harness/r5/external/gpu.py) tested retries, caps and reconciliation. No GPU trial, invoice, operational tail or measured cost. | Finance and SRE to authorize one capped cold/warm pair plus cancellation with independently witnessed shutdown. |
| 13 | FAIL | [Decision queue](../../harness/r5/external/decisions.csv) records 182 unresolved items including all six Critical findings. No signatures or waivers. | Product Owner to route AUD-C-01 through AUD-C-06 to the listed authorities with evidence and conditions. |
| 14 | FAIL | [171 source rows](../../harness/r5/external/trace.csv) have locators and reference digests. Seven scoped observations, 164 context references. [Two receipt cases](../../harness/r5/custody/evidence.json) use ephemeral local identities. VER-FR-009 / VER-QA-009 | Independent QA to sign and replay accepted and denied histories both ways and expand to every required assertion. |

## Disposition

G0 still requires complete licensed paths and independently controlled processing. G1 inherits the import gaps and needs calibrated assurance and independent delivery controls. G2 requires scored quality and measured economics. Governance and custody span all three. No production deployment or customer support commitment. On drift quarantine the new evidence, retain originals and revert to the R4 assessment pending investigation.

Start with [external validation programme A](external-validation-r5.md) for metadata only. B remains pending by direction. No unapproved external work was initiated. Decisions and requirements remain at their recorded status.
