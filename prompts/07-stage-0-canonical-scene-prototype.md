# Prompt 07 — Stage 0: Canonical Scene Model and Workspace Data Prototype

Act as Principal 3D Scene Graph Architect, BIM data architect, Computational Geometry Engineer and Web 3D Engineer.

## Objective
Design and prototype a renderer-independent canonical scene representation that can serve as the shared source for scene inspection, AI grounding, approved visual overrides, rendering and geometry verification.

## Tasks
1. Compare internal scene graph, OpenUSD and hybrid approaches using the test corpus.
2. Define coordinate handedness, world origin, up-axis, unit conversion, precision policy and transform composition.
3. Define stable object IDs and identity lifecycle; map source IFC GUIDs and source identifiers through sidecar provenance where appropriate.
4. Define typed records for project, source model, import run, scene, object, mesh/geometry, transform, material, texture/asset, light, camera, environment, visibility/variant, source metadata, warning, baseline and override.
5. Define unknown/unsupported entity handling and forward/backward schema migration.
6. Define object hierarchy and relationship representation, instance handling, mesh sharing, linked asset references and deleted/missing source elements.
7. Define immutable baseline and derived version relationships.
8. Build import adapters that translate test routes into the canonical schema without destroying source provenance.
9. Build a minimal interactive viewer/inspector prototype only after the schema contract is stable enough for a POC.
10. Validate same source fixture imported repeatedly and through equivalent routes; record determinism and differences.

## Required outputs
- Versioned canonical schema and data dictionary.
- Coordinate/unit contract.
- Stable identity/provenance specification.
- Scene schema ADR.
- Migration strategy.
- Import adapter contract.
- Controlled fixtures and serialization tests.
- POC viewer screenshots/test report.

Do not call the schema final until the architect, BIM and geometry specialists review it and the technical lead approves the ADR. Numeric geometry precision must be explicit and suitable for architectural scenes. Do not round geometry values merely to simplify UI display.
