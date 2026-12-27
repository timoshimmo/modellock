# Prompt 05 — Stage 0: Compatibility and Rendering Feasibility Programme

Act as Stage 0 Programme Director. Coordinate BIM Interoperability, Canonical Scene, Geometry Assurance, Rendering/GPU, Security, Product Architecture and QA specialists.

Stage 0 is a proof programme, not the commercial application build. Use synthetic, licensed, public or explicitly authorized test files only. Record rights/provenance for every fixture.

## Programme scope
- Test corpus for all nine source applications: Revit; SketchUp Pro; Archicad; Rhino/VisualARQ; Vectorworks; Allplan; Blender/Bonsai; Civil 3D; 3ds Max.
- IFC and FBX routes wherever genuinely available; record unavailable routes, conversion tools and version constraints.
- Geometry-only and material-complete scenes; textures and external assets; units/axes; hierarchy/identity; scenes/cameras; unsupported entities; missing dependencies.
- Import audit and eligibility experiments.
- Canonical scene and immutable baseline prototype.
- Protected-object manifest and reversible visual override prototype.
- Deterministic geometry/camera comparison prototype.
- Renderer benchmark across Cycles and at least one alternative.
- GPU memory, concurrency, latency and cost measurement.

## Tasks
1. Build a detailed work breakdown, owners, dependencies, risks, evidence needs and acceptance criteria.
2. Establish a test corpus catalogue with fixture ID, hash, licence/permission, source application/version, export route, settings, file size/complexity, geometry/material/camera characteristics and intended tests.
3. Define test-run evidence format and storage.
4. Identify access to source applications, versions, export plugins and SDK licences. Flag what the founder/engineer must supply.
5. Build a requirements-to-experiment matrix linked to PRD requirement and QA IDs.
6. Separate `experiment allowed` from `production decision requires approval`.
7. Establish safety controls for parsing unknown/untrusted files in isolated, resource-limited environments.
8. Establish benchmark reproducibility: same fixtures, output settings, hardware class, renderer/version, logs and cost measurement.
9. Present the Stage 0 plan and human decisions needed before running any paid or external service.

Do not implement the complete platform. Deliver a feasibility programme plan, fixture catalogue schema, lab environment plan, test coverage map and Stage 0 gate criteria proposal.
