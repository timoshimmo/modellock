# R07-FBX · paired room controls · 30 December 2026

**Delivery blocked.** Two independent local launches per family on Linux, Debian Blender 4.3.2+dfsg-2 and packaged io_scene_fbx 5.12.5 writer and reader. See [package licence and version scope](../../r4/README.md). Original [R6 designs](../../r6/oracle/README.md) and generated BMPs only. No customer input, Revit runtime, outside operator, new seat or compatibility approval.

[Author script](job.py) builds an editable source, saves and reopens it and requires matching observations. It exports FBX binary 7400 and resets to factory settings before each reimport in the same process. Positions are world metres, right handed, Z up. The [report](evidence.json) stores the relative-path observation directly under FX01 and FX02, plus source and the FX02 embedded variant under other. Settings specify explicit overrides to factory defaults. Full private inventories in [runs](runs.json) record only byte counts and digests, including the compact JSON reports before pretty printing. Source and export bytes can vary with paths and time. Replay compares stable observations.

- 12 solids with 12 triangles each. Both levels, nested parent links, shared arm and seat meshes, custom IDs and mirrored transform signs survived. World face order reverses for negative determinants in the **observation** to preserve orientation. The saved model is unchanged. Mesh positions changed on every object, with maximum corresponding vertex drift about 8.60 × 10⁻⁷ m. No tolerance approved.
- FX02 used an embedded upright chart and linked roughness in the saved source. Blender's global FBX texture option made both external in one export and both embedded in another. Reported packed states, byte digests, chart UVs and material slot assignments were checked. Linked assets were present during both reads. This does not prove a standalone embedded import or mixed transport.
- The authored perspective view retained its lens, but lost active selection and exhibited clip and pose drift. No rebind. The lamp's 800 lumen and 3500 K custom labels round-tripped. Blender's 8 W placeholder is uncalibrated. No claim of photometric, camera or shader equivalence.

From repository root, supply a fresh directory under private scratch. Each fixture runs under the [lab worker](../../lab06/worker.py) with no sockets and bounded resources. The filesystem is shared. The script accepts no input model.

```sh
python -B harness/r7/fbx/run.py "$(mktemp -d)/trial"
python -B -m unittest discover -s harness/r7/fbx -q
```

## FX02 without companions

The separate [transport trial](transport.py) starts in private scratch, generates a fresh source, moves its entire directory aside and opens each export as the only file in a new directory and a fresh Blender process. The [new reader](isolated.py) disables image search. The [result](transport.json) records the per-export digest and checks both image paths. The embedded file alone reproduced all measured observations including both packed 8 × 8 BMP digests. The relative file still produced 12 meshes but both images had zero dimensions. Missing maps block appearance assessment. Both files remain ineligible for delivery. This tests absence at referenced paths, without claiming filesystem confinement.

Run `python -B harness/r7/fbx/transport.py` and compare observations excluding the variable source digests. The private scratch files are discarded on completion.
