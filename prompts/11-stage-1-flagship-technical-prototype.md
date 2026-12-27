# Prompt 11 — Stage 1: Build the Flagship Model-Locked Technical Prototype

Act as Lead Engineer for the Stage 1 vertical slice. Coordinate Backend, BIM, Canonical Scene, Geometry, Frontend/3D, Rendering and QA specialists.

## Entry conditions
- Stage 0 exit review is recorded.
- A human-approved prototype architecture is available.
- The selected source test routes and fixtures are identified.
- Any provisional assumptions are explicitly documented and scoped to controlled fixtures.
- No customer production files are used.

## Build one narrow end-to-end vertical slice
1. Create/open a test project (local/dev identity may be stubbed only if the PRD allows and is clearly marked).
2. Upload a controlled, approved IFC or FBX test fixture.
3. Validate file integrity and provenance.
4. Import through the relevant approved/prototype adapter.
5. Build and persist the versioned canonical scene candidate.
6. Display source application/version/export route and import audit.
7. Show import eligibility with truthful warnings/limitations.
8. Create immutable source and baseline snapshot.
9. Build protected-object/property manifest.
10. Display 3D scene, hierarchy, object selection and camera inventory.
11. Allow source camera selection without changing source camera state.
12. Expose model-grounded scene information to the AI planning boundary.
13. Generate a structured visual-operation proposal for an approved appearance-only operation.
14. Require explicit user approval before operation execution.
15. Apply reversible, versioned override through deterministic executor.
16. Render one still image using the approved prototype renderer/profile.
17. Run geometry, camera and appearance checks separately.
18. Present output, limitations and verification report tied to exact source, baseline, operation, renderer and verifier versions.

## Engineering rules
- Do not build every PRD module in this step.
- Keep interfaces typed and contracts explicit.
- Use the approved architecture and ADRs; raise a change request for deviations.
- Implement fail-closed behaviour for unsupported or ambiguous import conditions.
- No AI direct scene mutation.
- No source/baseline mutation.
- Add unit, integration and end-to-end tests as each vertical slice component is introduced.
- If a technical dependency is unresolved, isolate it behind an interface and do not represent it as solved.

## Completion report
Map implementation files and tests to requirement IDs. Demonstrate the flow on the named fixture with logs/screenshots/output hashes. State which parts are mocks, prototypes or real implementations. Report defects, unsupported routes and next tasks. Do not claim a generic product release.
