# Proposed audit and eligibility rules

## Import audit contract

Join [matrix](evidence/matrix.csv) rows to the [campaign](evidence/index.json) by evidence file and fixture suffix. The final suffix selects import or missing. The latter uses the same FBX hash and omits the named companion. Preserve distinct run IDs for each future attempt per [run record](../run-record.md).

| Field group | Meaning and evidence |
|---|---|
| Identity | Campaign UTC, fixture ID, source generation, operator and rights reference, primary and companion byte counts and SHA-256. Generated inputs are identified by lab script hashes. |
| Provenance | Keep user declaration, operator toolchain, detected header and inference separate. Record app, build, route, converter chain, settings and confidence per fact. Never fill unknown exporter versions from an importer. |
| Observation | Record schema or variant, raw coordinate basis, units and metadata. Store importer build, settings, profile and separate inventories before and after. Each summary comparison is [field, expected, actual, outcome]. Long values use a SHA-256 of sorted-key JSON. Residuals are measured differences. |
| Decision | Record unsupported, lost, unknown and absent-at-source separately. Attach severity, impacted IDs, recovery action, eligibility, policy revision and reviewer. All present cases inherit BLOCKED for production. Matrix status describes exact checks only. |
| Evidence | Link source and output digests, warnings, attempt count, replay digest, review, expiry and supersession history. In this snapshot the two attempts per mode are summarized together. repeat_sha256 covers the normal import. The runner separately checks equality of both missing reports. |

The generated sources have operator evidence from fixed scripts and tool versions. IFC header reports IfcOpenShell 0.8.4-e8eb5e4. FBX detected version is 7400. Neither header proves authorship. With no user declaration record absence. In the ING-QA-105 control a declaration of 7500 against detected 7400 produces CONFLICT, retaining both. Agreement is corroboration only. Resolve conflicts through operator evidence before binding a route.

## Proposed severity order for ING-FR-009

Apply the strictest applicable row. Interoperability and QA must approve ML-A10-02 and ML-002-D5-05 before any promotion. Missing policy or a new unclassified case defaults to BLOCKED.

| Condition | Proposed ceiling | Recovery |
|---|---|---|
| Wrong owner, expired rights, integrity or format mismatch, scanner uncertainty, unsafe archive, remote link, parser failure or quota breach | BLOCKED | Quarantine. Reauthorize or request clean bounded input. |
| Unknown unit, axis, origin, invalid transform, lost protected geometry, broken instance placement or required linked model absent | BLOCKED | Request a corrected export and repeat the independent geometry audit. |
| Conflicting provenance, ambiguous identity, hierarchy, class, variant or unsupported entity with uncertain protected scope | PREVIEW_ONLY when safe inspection is authorized | Resolve source facts and reconstruct membership. Escalate possible geometry loss to BLOCKED. |
| Required camera missing, active binding lost, projection or clip drift without approved tolerance | PREVIEW_ONLY | Recover the intended view and repeat camera checks. An intentionally camera-free model needs a separately approved new view. |
| Unexpected texture, UV, material, light or world loss proven appearance-only | RENDERABLE_UNVERIFIED only with a reviewed downgrade and explicit disclosure | Restore assets or approve a reversible visual override. If displacement, opacity or visibility could hide geometry, hold at PREVIEW_ONLY or BLOCKED. |
| Intentional geometry-only model with complete protected facts, or complete rich scene, all mandatory checks passed under an approved profile | RENDERABLE_VERIFIED eligibility only | Require subsequent independent geometry and camera verification for each render. |

The internal register is private. No publisher exists in this lab. Future publication requires exact source/exporter/importer and renderer profiles, current dimensional results, rights and redaction review, independent reviewer and separate authorized publisher, dated approval and expiry. Invalidate on any changed tuple, evidence, dependency, policy or elapsed validity. Preserve prior results. Follow the [approval matrix](../../governance/approval-matrix.md). No generic format badge follows from a successful comparison.
