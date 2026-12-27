# MODELLOCK engineering goals

## Product outcome
Build a professional model-grounded architectural visualization product that helps architects and interior designers create photorealistic still images from supported 3D design models while preserving protected design intent within documented, route-specific verification limits.

## Core user journey
Create project → upload supported IFC/FBX file → validate source and dependencies → import through a route-specific adapter → build canonical scene → inspect source/import audit → snapshot immutable baseline and protected manifest → inspect scene/camera/materials → describe visual intent → AI proposes structured operation → deterministic policy validates → user approves → reversible override is applied → preview/final render → independently verify geometry/camera/appearance → deliver output, lineage and report.

## Product scope
Mode A (Model-Locked Rendering) is flagship. Stage 0 proves compatibility/render feasibility; Stage 1 delivers a controlled end-to-end technical prototype; Stage 2 delivers the commercial pilot MVP; Stage 3 is evidence-led expansion only. Primary output is still imagery. Mode B (Sketch-to-Render) is experimental and must never imply Mode A assurance.

## Non-goals for initial MVP
Full BIM authoring, automatic redesign in Strict Render, exact scene reconstruction from one image, animation/video, construction documentation, full collaboration suite or feature parity with every renderer.

## Success means
- Supported import routes are accurately evidenced and documented.
- A shared versioned canonical scene representation supports adapters, viewport, AI grounding, renderer and verifier.
- Source/baseline is immutable; approved visual overrides are reversible and versioned.
- AI cannot bypass policy or approval.
- Geometry, camera and appearance checks produce honest, evidence-linked results.
- Repeatable professional still renders are produced within measured quality, latency and cost envelopes.
- Cross-device essential workflow, data confidentiality, observability and operational controls are demonstrated.
- Required customer-pilot quality, trust, adoption and unit economics are measured before expansion.
