# Stage 0 remediation R2 · Prompt 10 exit review

**28 December 2026 · HOLD Stage 1.** The new worker denied the sibling-file access that failed in R1. This fixes the tested path for two pinned, in-memory file inspections. The original importer still has the R1 limitation. Keep external files out of both labs. No human approval, exception, pilot release or cloud spend is recorded.

Reviewed base 07002d0c3fa8d404a4424998c2f57fb6ec1ea029 plus the [R2 checks](../../harness/code_review/remediation-r2.md) under [Prompt 10](../../prompts/10-stage-0-exit-review.md), Master v1.3 §6.3 LOCAL-M-B056R01–02, §15, A13.8, feature PRDs 001–012 v1.3 and 013 v1.1. The [original thresholds](exit-review.md), [R1 findings](remediation.md) and [approval routing](../governance/approval-matrix.md) remain in force. PASS covers the bounded demonstration only. Missing essential proof is FAIL. No signed, time-limited noncritical exception permits a conditional pass.

## Five pass, zero conditional, nine fail

| ID | Result | Evidence, threshold and remaining risk | Owner and smallest next check |
|---|---|---|---|
| 01 | PASS | [Nine apps and 18 application-format cells](ingestion/evidence/matrix.csv) retained. | Product to confirm operators and exact versions. |
| 02 | FAIL | Only Blender FBX exercised. [Confined reader](../../harness/r2/parser-notes.md) again found View but a different default camera. No proven unavailable route. | BIM to validate an explicit view map on one licensed export, then cover 17 NOT_RUN cells. |
| 03 | FAIL | [Pinned source digests](../../harness/r2/isolation.json) constrain the experiment to generated FX02 bytes. No complete vendor permission chain. | QA and licensing to seal operator, exporter, settings, source, dependencies, expiry and custody for one real pair before expansion. |
| 04 | FAIL | [R2 boundary](../../harness/r2/README.md) denied all seven probes. Marker, timeout and output cap worked. Full file conversion, cross-identity separation, crash cleanup and production scanning remain unproved. | Security to witness two concurrent jobs under distinct identities on an isolated host, including Blender, bounded decoding, supervisor death and cleanup. |
| 05 | PASS | [ADR-006](../architecture/adr/ADR-006.md) remains provisional. Coordinate and site-offset regression passed. | Architect to validate a second independently surveyed site. |
| 06 | PASS | [R1 archive](../../harness/remediation/bridge/README.md) hashes rechecked through six new renders. Original source and baseline unchanged. | Scene lead to restore a sealed copy with independent custody. |
| 07 | PASS | [Six IFC occurrences](../../harness/remediation/ifc/README.md) reproduced. Confined projection agrees on six source IDs. Earlier FBX inventory covers ten. | Geometry to witness the next authored hierarchy before extending claims. |
| 08 | PASS | Historical tint and restore controls repeated. [R1 bridge](../../harness/remediation/bridge/results.json) capture packet and comparison plate reproduced. | QA to challenge live approval and another shared mesh. |
| 09 | FAIL | [Three new models](../../harness/r2/calibration/README.md) exposed 12 geometry and six camera false alarms across two mocked profile paths. Exact comparison detected all 18 intentional edits. | Geometry, QA and Product to freeze conversion provenance and error budgets before another blind evaluation. |
| 10 | FAIL | [17 receipt trials](../../harness/r2/authority/README.md) withheld uncertain results including pre-stage substitutions. No distributed publication or live policy exercised. | Platform and QA to repeat revocation between independent staging and publication services with one interrupted transaction. |
| 11 | FAIL | [Matched CPU trials](rendering/results.md) and imported-view replay retained. Framing, complete shader evidence and human scoring remain missing. | Rendering to lock the authored view and verify both material mappings before blind review. |
| 12 | FAIL | [Cost and queue simulation](rendering/operations.md) reproduced. No GPU device, VRAM observations, accepted-output pricing or invoice. | SRE and Finance to seek written limits and a dated quote for one cold and warm pair with cancellation. |
| 13 | FAIL | [Six critical findings](exit-blockers.md) remain partially resolved. The existing 183-row register identifies owners and required authorities. Signatures are missing. | Product Owner to route security, eligibility and error-policy decisions to the named authorities first. |
| 14 | FAIL | [14 scoped links](../../harness/r2/trace.csv) join source requirement and QA IDs to measured R2 observations. Missing signed custody and complete assertion evidence across the [171 planned links](coverage.csv). | Independent QA to countersign a positive and denied chain, then expand by claim. |

## Decision implications

G0 fails on routes, rights and containment. G1 inherits import loss and still lacks calibrated outcomes and publication assurance. G2 lacks verified material fidelity, human review and measured GPU economics. Rows 13–14 apply to all three. Retain all previous restrictions. Reject unexpected hashes, quarantine discrepancies and disable the affected lane on any boundary regression. Never fall back to the earlier worker for outside inputs.

The immediate investment decision is whether to fund an independently witnessed isolated host and licensed fixtures. The next internal check can use the same generated pair. External operation requires the [programme permissions](README.md) and a cost cap. No reliable spend estimate follows from CPU trials.
