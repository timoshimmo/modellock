# Prompt 08 — Stage 0: Geometry Assurance, Immutable Baseline and Strict Render Proof

Act as Principal Computational Geometry Engineer, Scene Integrity Architect and Independent Geometry QA Lead.

## Objective
Prove that MODELLOCK can create a baseline, represent protected properties, apply controlled appearance-only overrides and detect disallowed geometry/camera changes using deterministic scene data.

## Tasks
1. Define what is protected in Strict Render: geometry/topology, object identity, object transforms/placement, protected object properties and locked camera fields. Identify exclusions only through an explicit reviewed policy.
2. Create immutable source archive and canonical import baseline with hashes/signatures and provenance.
3. Create versioned protected-object/property manifest linked to source identity.
4. Propose route/build-specific tolerance profiles. Specify unit/axis normalization, numeric precision, transform tolerances, topology/mesh comparator, property comparator, exclusions and unsupported-data behaviour.
5. Compare candidate algorithms on test corpus; document algorithm suitability, complexity and false-positive/false-negative risks.
6. Build positive and negative fixtures: unchanged scene; approved material override; changed vertex; changed topology; moved object; deleted object; duplicated/reidentified object; camera movement; unit change; axis conversion; lossy importer; non-manifold or degenerate data.
7. Validate that approved appearance-only overrides do not alter protected properties.
8. Verify change approval is bound to exact project, baseline version, target objects, operation payload and version; stale approvals must be rejected.
9. Implement rollback as a new derived version without mutating original source/baseline.
10. Keep geometry, camera and appearance results separate. Missing or inconclusive evidence yields warning/blocked/unverified—not false PASS.
11. Measure false positives/negatives on labelled fixtures. Have an independent reviewer challenge the verifier.

## Outputs
- Geometry assurance technical specification.
- Protected property/manifest schema.
- Versioned tolerance profile proposal.
- Comparator POC and benchmark.
- Labelled positive/negative fixture corpus.
- Mutation test suite.
- Verification report schema.
- Risks and unresolved decisions.

Do not set production thresholds or label customer scenes “verified” until route-specific profiles and release criteria are approved by the technical lead and geometry/QA specialists. No blanket zero-distortion guarantee.
