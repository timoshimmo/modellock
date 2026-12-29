# R4 Blender authoring probe

Use only an empty private working directory under the lab worker. The script accepts FX01 or FX02 and no input file. From the repository root run the following per case.

```sh
root=$PWD
d=$(mktemp -d)
mkdir "$d/work"
(cd "$d/work" && HOME="$d" OPENBLAS_NUM_THREADS=1 python -IS "$root/harness/lab06/worker.py" /usr/bin/blender -b --factory-startup --disable-autoexec -t 1 --python-exit-code 1 -P "$root/harness/r4/blender/author.py" -- FX02)
```

The newly authored model has two triangulated boxes in right-handed Z-up metres. Deck spans (0,0,-0.25) to (4,2,0), Screen (0,1.75,0) to (2,2,3). FX02 adds two coated Principled materials and two perspective cameras. No textures, external assets or linked libraries are required. These are new partial family probes. The authoring script checks its inventory before and after reopening the saved blend. source.json records the reopened meshes, camera names and active binding. The FBX writer exports that scene. A factory reset clears the scene before reimport in the same Blender process. fbx.json records settings, compared fields and exact differences. Other operator settings retain factory defaults.

Both runs preserved the ordered triangle lists. Vertex distances measure corresponding world positions by index in Blender precision. No tolerance was approved. Both camera objects retained their custom IDs, but the active binding disappeared. Only a unique imported ID matching the authored selection yields a candidate. No binding is applied. Camera transforms and clipping changed and the coat weights dropped from 0.5 to zero. No framing or visual equivalence was demonstrated. Independent view approval, second-reader checks and authority over the sidecar are unresolved. Do not use this same-library test to authorize rendering or process external models.
