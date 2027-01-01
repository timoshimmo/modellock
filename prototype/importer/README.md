# Atrium 01 · synthetic FBX control

31 December 2026. This original interior was generated locally from [author.py](author.py), including all geometry, colours and camera data. It contains no third-party assets, linked textures, lights, animation or customer files. Use only in this controlled Stage 1 experiment. Engineering observation only. Independent compatibility review is pending.

| Field | Value |
|---|---|
| Source and adapter | Blender 4.3.2+dfsg-2 on Linux, bundled io_scene_fbx 5.12.5 on both sides, local importer v1 |
| Route | Blender FBX plug-in, binary 7400. Meshes and camera, metre units, forward −Z and up Y in exchange, FBX_SCALE_UNITS, scale 1. No modifiers or baked animation. |
| Input identity | [room.fbx](room.fbx), SHA-256 in [pins.json](pins.json) under `source`. The application and [worker](worker.py) each check the bytes before parsing. |
| Import | Metadata orientation, scale 1, no image search, custom property import or animation. One material with constant opaque base colour per mesh. Blender auto-execution disabled. |
| Candidate | [expected.json](expected.json), pinned under `scene` using sorted keys, compact UTF-8 and finite JSON numbers. This is a comparison reference. The application imports the FBX anew. |

The candidate uses right-handed world metres, Z up, mesh names as IDs scoped to this source, explicit parent references, world vertices, indexed triangles and sRGB hex colours. Object transforms are already included in the vertices. The perspective camera has a row-major world matrix, local −Z look direction, +Y up, horizontal field of view in degrees and clipping distances in metres. The authored viewport is 16:9. FBX loses the active camera selection. The prototype must explicitly select Interior from the imported inventory.

[Measurements](observations.json) compare the imported candidate with the generated design. All 79 mesh names, 68 parent links and quantised colours match. Maximum corresponding vertex displacement was about 0.67 micrometres. Camera matrix and clipping values also drifted. The observations describe one local run. They establish no design tolerance or interchange guarantee. Downstream checks can compare to the exact imported baseline only. Other scenes, textures, independent host isolation and general FBX compatibility remain outside this control.

## Reproduce

Run `python -B -m unittest prototype.importer.test_room -v` from the repository root. The tests exercise separate limited Blender processes, compare the pinned source import byte for byte, reject an altered source, check triangle winding and recompute the design observations. Re-exporting into private scratch generates the design reference. Export metadata can vary between runs. Keep the original fixture and both pins together.

Trace to [Stage 0 coverage](../../docs/stage-0/coverage.csv) for ING-FR-001, SCN-FR-001 and GEO-FR-004. The local tests do not close those requirements.

## Stage 1 R1 readback

For this single allowlisted FBX the worker writes [facts.json](facts.json) alongside the candidate. It obtains Model IDs from the pinned FBX and measurements from Blender. The coordinator matches every byte to the checked reference and stores a content-addressed copy before admitting the room. [Inventory](../inventory.py) verifies the reference hash on replay. Each protected/2 object carries placement matrices, world bounds, topology and mesh hashes, triangle and original polygon counts, parent, source-local ID and the one assignment covering all triangles. IFC identifiers are unavailable on this route.

The import-audit/1 result uses the original base colours, including after a tint. Blender shader defaults cannot establish author intent. This input has no external or embedded textures, lights or UV layers. Media are outside this worker's allowlist. Declared-asset test doubles exercise classification only. A verified delivery remains ineligible. See [R1 results](../../docs/stage-1/remediation-r1.md).

## R2 exchange contract

The [contract tests](test_contract.py) cover fbx-facts/2 and import-audit/2. The worker ties each Model ID to one mesh or camera, reads the FBX axes, units, world zero and camera attributes and compares them with the evaluated scene. Interior has a 38 mm lens, 36 × 24 mm film and a 960 × 540 frame. Film and frame aspect differ. The local origin has no surveyed datum. Active selection remains unavailable. Multiple cameras, ambiguous source IDs and unrecognised facts versions stop the import.

The room/1 and protected/2 formats remain in use. The changed facts digest gives this build a separate baseline. Keep R1 stores with bc7a515 and import the pinned source into a new R2 store. There is no in-place conversion. [Texture and UV controls](../../harness/stage1/r2/assets/README.md) run in an isolated test directory on generated panels. Their bytes cannot enter the application.

## R3 input and output limits

The coordinator rechecks the pinned source bytes after import. It opens each returned file once without following final symlinks, requires a single-link regular file and checks size and change time around a bounded read. Scene and capture JSON are each limited to 256 KiB, facts to 64 KiB, the still to 4 MiB and verifier output to 4 KiB. Duplicate object keys, non-finite numbers and malformed responses stop the affected path. The parent scratch directory is trusted. This reduces the risk of unintended reads without claiming independent isolation.

The [multi-camera rehearsal](../../harness/stage1/r3/bim/README.md) exercises a separate generated scene. No route or input has been added to the room allowlist.
