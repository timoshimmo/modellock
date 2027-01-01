# Nested-01 · Stage 1 R3

Run from the repository root. The second command prints a fresh [summary](summary.json).

```sh
python -B -m unittest harness.stage1.r3.bim.test_nested -v
python -B -m harness.stage1.r3.bim.test_nested
```

The [worker](worker.py) generates one synthetic scene inside the lab06 limits through `prototype.jobs.execute`. Blender 4.3.2 and io_scene_fbx 5.12.5 export empties, meshes and cameras to binary FBX 7400 using −Z forward, Y up and FBX_SCALE_UNITS. A clean factory scene imports it without image search, manual orientation, animation or custom properties. The pre-export snapshot is the comparison oracle. The imported snapshot is the baseline for a reversible diagnostic edit.

| Criteria and partial FR / QA pairs | Observations |
|---|---|
| 02, 03 · SCN 001, 002, 003, 005, 009 | Six FBX Model records match by unique name and kind, mapping Null to EMPTY only in this diagnostic. [Tests](test_nested.py) reject duplicate IDs, duplicate names, zero ID, unknown name and wrong kind on parsed camera records. Both perspective cameras retain 24 and 65 mm lenses. Clip distances and matrices drift. Active Wide becomes unset. No default view selected. |
| 05 · GEO 002 | Site → Bay → East and West retains rotations and nonuniform scaling with numerical drift. Local vertices, quads and ordered triangles match. Maximum absolute world vertex component difference is 9.5367431640625 × 10⁻⁷ m for each panel. Row-major transforms use right-handed Z-up metres at FBX zero. No tolerance applied. |
| 06 · ING 006, MAT 001, 002 | West swaps slot indices. Resolving each face and triangle through its own slot table recovers the authored material name and exact constant Base Color. No UVs or images authored. See [R2](../../r2/assets/README.md) for image recovery cases. |
| 09 · GEO 007, VER 005 | East and West share Tile. Assigning a tinted copy to East slot zero changes only its name and colour in the recorded scene. Reassigning the original restores all captured fields exactly. |

Each run checks the FBX byte hash before discarding temporary files. The archive comparison excludes date, source hash and file-local numeric IDs after validation because exporter metadata and IDs vary. It compares all remaining fields exactly, including the imported snapshot digest. Regenerate and review after any build, fixture or settings change.

The pinned room importer denies this source with `UNSUPPORTED_FIXTURE`. Independent review, authorised route evidence, tolerances and appearance fidelity remain open. This trial has no product approval workflow, compatibility or delivery authority.
