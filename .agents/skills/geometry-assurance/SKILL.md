---
name: geometry-assurance
description: Design, implement or independently review deterministic 3D scene-data verification and geometry fixtures. Use whenever baseline integrity, geometry comparison or Strict Render is touched.
---

# Geometry assurance workflow

1. Identify the exact source baseline, canonical scene version, route profile and protected properties.
2. Keep source file and baseline immutable; store visual overrides separately and version them.
3. Compare structured scene data deterministically. Pixel/image similarity or an LLM opinion cannot establish geometry integrity.
4. Specify unit/axis normalization, identity reconciliation, numerical precision, transforms, mesh/topology/property comparison, exclusions and versioned tolerance profiles.
5. Build positive and adversarial negative fixtures; measure false-positive and false-negative behaviour.
6. Treat missing or inconclusive evidence as `BLOCKED`/not verified, never `PASS`.
7. Keep geometry, camera and appearance outcomes distinct.
8. Require independent QA review. Never invent tolerances; label proposals pending approval.
