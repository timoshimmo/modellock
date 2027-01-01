# R2 · 06 · Synthetic texture recovery

Partial evidence for ING-FR-006 / ING-QA-006, MAT-FR-001 / MAT-QA-001 and MAT-FR-002 / MAT-QA-002. From the repository root, run the controls and optionally print a fresh audit.

```sh
python -B -m unittest harness.stage1.r2.assets.test_assets -v
python -B -m harness.stage1.r2.assets.test_assets
```

[Worker](worker.py) runs under `prototype.jobs.execute` and the Linux lab06 limits in a temporary directory. Blender 4.3.2 with io_scene_fbx 5.12.5 exports binary FBX 7400, meshes only, −Z forward, Y up, animation off. Each import starts with an empty factory scene, image search, custom properties and animation disabled. No uploaded input is accepted.

| Trial | Inputs | Classification | Incomplete panels |
|---|---|---|---|
| complete | Relative PNGs, both supplied | complete | none |
| oneMissing | Same FBX, Slate PNG absent | partial | Slate |
| bothMissing | Same FBX, neither PNG supplied | missing assets | Oak and Slate |
| noSlateUV | Both PNGs, Slate exported without UVs | partial | Slate |
| packed | COPY with embedded PNGs, no sidecars | complete | none |

Blender retained shader links even for missing PNGs. The worker checks FBX Texture and Video references, the linked Base Color image, packed or external bytes and decoded 2 × 2 pixels where available. [Tests](test_assets.py) check material assignments, UV corners and `prototype.inventory.classify` results. [Summary](summary.json) records the UTC run date and hashes. Exporter metadata and temporary paths vary. Tests check source hashes within each run and compare the remaining observations across runs. Temporary binaries are discarded.

“Complete” covers only these authored dependencies. All five imports were refused by the pinned room entry point. Independent isolation, licensed route evidence, appearance fidelity and eligibility review remain open. No route, verified rendering or delivery approval follows.
