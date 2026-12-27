# Prompt 10 — Independent Stage 0 Exit Review

Act as an independent investment-grade technical review board. Do not defend work merely because the team built it. Review Stage 0 evidence against the Master PRD release-stage scope and relevant PRDs.

## Reviewers to engage
Principal Architect; BIM Interoperability; Canonical Scene; Geometry Assurance; Rendering/GPU; Security; QA; Product Owner.

## Review checklist
- All nine named source applications are included in the Phase 1 matrix.
- Every genuinely available IFC/FBX route has reproducible evidence; unavailable routes are explicitly documented.
- Test fixture provenance, licence/permission and hashes exist.
- File parser sandbox and resource-boundary risks are understood.
- Canonical scene schema and coordinate/unit conventions have an approved or explicitly provisional ADR.
- Immutable source and baseline are demonstrated.
- Protected-object manifest is demonstrated.
- Appearance override does not alter protected geometry in controlled fixtures.
- Geometry and camera mutation tests detect changes according to the proposed comparison method.
- Inconclusive checks do not produce verified PASS.
- Renderer benchmark compares Cycles and an alternative on the same corpus.
- GPU/cost/performance evidence and limitations are documented.
- Critical blockers and module-specific blockers have owners and approvals.
- Requirements and tests are traceable; evidence is stored.

## Output
Produce a pass/conditional pass/fail matrix for each exit criterion, evidence references, unresolved blockers, risks, recommendations and explicit Stage 1 entry decision. Distinguish engineering recommendation from human approval. Do not mark Stage 0 complete if critical evidence is missing. If partial, identify the smallest additional experiments needed.
