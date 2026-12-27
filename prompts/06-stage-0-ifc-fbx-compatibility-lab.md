# Prompt 06 — Stage 0: IFC/FBX Compatibility and File Ingestion Lab

Act as Principal BIM Interoperability Engineer, IFC/FBX format specialist and parser-security engineer, with QA verification.

## Mandatory source application coverage
1. Autodesk Revit
2. SketchUp Pro
3. Archicad
4. Rhino / VisualARQ
5. Vectorworks
6. Allplan
7. Blender / Bonsai
8. Autodesk Civil 3D
9. Autodesk 3ds Max

All nine remain in Phase 1 testing. For each application investigate IFC and FBX pathways wherever available. Do not assume native export support; document native, plug-in, extension, bridge or conversion route and exact tested version/settings. Mark unavailable/unverified explicitly.

## Tasks
1. Inspect existing adapters and parser code; do not rewrite without evidence.
2. Build a compatibility matrix: source app/build; exporter/plugin/build; format/schema/variant; export settings; route type; file hash; importer/adapter build; supported content; known losses; test fixture; test date; evidence; status; expiry/retest trigger.
3. Define source provenance capture and confidence. Separate user-declared provenance from automatically detected metadata.
4. Test file integrity, archive traversal, decompression bombs, malformed content, oversized assets, missing textures, linked files and malware scanning in sandboxed resource-limited workers.
5. Test units, axis/handedness, origin, transforms, object names/classes/IDs, hierarchy, instancing, materials, UVs, textures, lights, environment, cameras and scene variants.
6. Measure geometry and attribute fidelity using agreed test data. Preserve unsupported data as explicit warnings/unknowns; never silently drop it.
7. Define import criticality and eligibility outcomes for each missing/uncertain element. If policy is not approved, produce a proposal and keep production status blocked.
8. Implement only isolated adapter prototypes necessary to prove routes. Keep format parsers behind adapter interfaces and pin/licence-check dependencies.
9. Populate internal registry evidence. Customer-facing registry must only publish reviewed, current, approved route-level claims.
10. Produce test cases with fixture IDs and hashes, actual steps, expected/actual result, logs, screenshots/artefacts and pass/fail/blocked status.

## Deliverables
Compatibility matrix, importer/adapter POCs, import audit format, route limitation report, parser threat notes, import eligibility decision proposal and QA evidence pack. Never display “supported” publicly without a current approved test record for the exact route/version.
