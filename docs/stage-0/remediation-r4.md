# MODELLOCK Stage 0 · R4 licensed routes and Prompt 10

**29 December 2026 · HOLD Stage 1. Five bounded passes, zero conditional passes and nine failures.** Two of 18 cells have partial local controls. One of nine source application families exercised. No validated compatibility, outside intake, release, spending or Stage 1 authorization.

Reviewed 607dabd and the [R4 record](../../harness/code_review/remediation-r4.md) against [Prompt 10](../../prompts/10-stage-0-exit-review.md), Master v1.3 §§6.3, 7 and 15, A13.8, PRD-003 v1.3 §3 and the [original thresholds and PRD references](exit-review.md). Carry forward [R3](remediation-r3.md) where evidence has not changed. The owner column assigns the next experiment. Human approvers remain as specified in the [approval matrix](../governance/approval-matrix.md) and [exit register](exit-blockers.md). No signed waivers or human approvals received.

## Exit matrix

| ID | Result | Evidence and residual risk | Owner and smallest next check |
|---|---|---|---|
| 01 | PASS | [Current register](../../harness/r4/routes.csv) covers nine applications × two formats against the [original slots](route-access.csv). REG-FR-008 / REG-QA-008 | Product to identify licensed operators and approved build ranges. |
| 02 | FAIL | [Six trials](../../harness/r4/fixtures.csv) across two partial controls and three paths. No sighted non-Blender operator builds. 16 cells NOT_RUN. | BIM to obtain a licensed Revit build and exporter record, exercise a complete geometry and interior pair, then repeat for each path or document exact-build unavailability. |
| 03 | FAIL | [File hashes](../../harness/r4/runs.json) and open-source package records support synthetic local work. [Packet checks](../../harness/r4/rights/README.md) cannot authenticate custody or permission. | Licensing and QA to countersign source, companion and derivative rights for one complete pair with retention and expiry. |
| 04 | FAIL | [Local VM](../../harness/r3/vm/README.md) covered historical controls. R4 workers share a filesystem. No independently witnessed confinement, quotas or scanner assurance. SEC-FR-010 / SEC-QA-010 | Security to validate both stacks on a separately controlled host. Independent trial pending by direction. |
| 05 | PASS | [ADR-006](../architecture/adr/ADR-006.md) permits provisional investigation. Coordinate and site controls repeated. | Architecture to review independent site landmarks before adoption. |
| 06 | PASS | [R1 baseline](../../harness/remediation/bridge/README.md) and immutable source digests retained. Guest supervisor checked copies after import. | Scene lead to verify recovery from independent sealed storage. |
| 07 | PASS | [IFC source inventory](../../harness/remediation/ifc/README.md) and FBX occurrence checks retained. Six IFC identities and ten FBX objects observed. | Geometry to repeat the ancestor challenge on a separately authored model. |
| 08 | PASS | [Scoped tint and rollback](geometry/evidence/lineage.json) and shared-mesh checks remain bounded to lab authority. | QA to witness live authority and a separate shared mesh. |
| 09 | FAIL | [Conversion controls](../../harness/r3/geometry/README.md) use simulated provenance. R4 FBX exhibits small nonzero drift plus camera differences. GEO-FR-004 / GEO-QA-004 | Geometry and QA to calibrate unseen positive and negative mutations against authenticated conversion records before Product approves tolerances. |
| 10 | FAIL | [Private publisher](../../harness/r3/publication/README.md) rejected revoked attempts and recovered interrupted transactions. Services share identity, database and test authority. RND-FR-008 / RND-QA-008 | Platform to separate issuer, verifier and store identities, then revoke a delayed reply across a network partition. |
| 11 | FAIL | [CPU comparison](rendering/results.md) and [protected replay](../../harness/remediation/bridge/results.json) lack matched author framing, complete shaders and independent scores. R4 exposes active camera loss. | Rendering to validate a signed view mapping and shader transfer on both adapters before blind scoring. |
| 12 | FAIL | [Economics](rendering/operations.md) remain illustrative. No GPU, provider trial, invoice or accepted-output cost. | SRE and Finance to obtain prices and written limits before a cold and warm pair with cancellation. |
| 13 | FAIL | [All six critical findings](exit-blockers.md) retain open decisions. Role assignments are not signatures. | Product Owner to route processing, eligibility and geometry decisions to [required authorities](../governance/approval-matrix.md). |
| 14 | FAIL | [R4 checksums](../../harness/r4/evidence.sha256) extend the [earlier trace](../../harness/r2/trace.csv). No complete signed chain across [171 planned links](coverage.csv). | QA to countersign one accepted and one denied case from source through receipt, then expand. |

G0 is blocked by route coverage, rights and security. G1 inherits import losses and lacks calibrated verification and independent authority. G2 still lacks matched quality and measured economics. Criteria 13–14 apply to all three. No threshold or register status changed.

## Route decision

The [lab record](../../harness/r4/README.md) separates packaged FBX, native Bonsai operators and the custom IFC conversion. Scope is local execution on two original partial fixtures. IFC handoff deliberately omits cameras and full shaders. FBX keeps camera IDs but loses selection. Do not infer author intent from the first imported view. Withhold delivery on unexplained drift. Refer to [R3 independent retest](remediation-r3.md) before expanding beyond local controls.

REG-FR-001, REG-FR-002, REG-FR-008 through REG-FR-011 and REG-QA-101 through REG-QA-104 receive supplemental discovery and negative evidence only. ML-002-D5-01 and ML-003-D5-01 through ML-003-D5-04 remain open for authority review. No change to the six Critical dispositions or original acceptance criteria.
