# R5 · explicit view and coating rehearsal

**30 December 2026 · private synthetic control, delivery blocked.** Criterion 11 still lacks independently reviewed fidelity. The [source](../../r4/FX02/source.json) and [round trip](../../r4/FX02/fbx.json) have fixed hashes checked before and after rendering. Only the two imported world-space meshes enter the candidate. The probe does not repair the immutable FBX, rewrite its missing active binding, reverse its vertex drift or approve a scene.

The R4 author selected Primary. Both its name and unique custom ID must agree with the pending candidate in the sidecar. The user has not authorized a rebind. A temporary job reproduces the author view solely to test its representation. Directly assigning the pose matrix in Blender introduced about 2.53 × 10⁻⁷ drift in two entries during commissioning. The final Cycles worker uses the [original authoring rule](../../r4/blender/author.py) with the explicit target (2, 1, 1) and compares the resulting evaluated matrix exactly. There is no inferred look target for other inputs. Mitsuba flips local X and Z to represent this perspective pose and reads it back in Blender axes. Horizontal angle is 2 atan(36 / 96) in radians, converted to degrees and rounded once to binary32. Both readers matched pose, ID, clip distances and the applicable projection parameters. This says nothing about unmeasured lens effects or a general conversion tolerance.

## Observations

The [plate](pair.png) shows Cycles above Mitsuba, imported coat on the left and authored coat on the right. Each frame uses two meshes, 24 triangles, two opaque materials, an untextured 0.35 environment and a point light at (3, −2, 5), 220 W or 220 / (4π) intensity. Both workers read back every vertex, triangle, material assignment, base RGB, metallic, roughness and coat before and after rendering. The [capture](evidence.json) records exact agreement with each requested subset. Changing the two weights from 0 to 0.5 changed 22,727 of 57,600 pixels in Cycles and 22,311 in Mitsuba, counting any unequal linear half-float RGB channel. Two fresh repeats produced identical captures, decoded frame hashes and plate bytes.

Coat Weight and clearcoat are different BSDF controls. Equal parameter values do not imply equal shading. Engine-specific defaults, filtering, normal treatment and sampling remain. The original framing crops the top of Screen and the Mitsuba samples show bright speckles. No crop correction was applied. No textures, UVs, layered node graphs or transparency were evaluated. Independent experts must assess a larger rights-cleared corpus with calibrated references, signed view choices and blind quality scoring before an appearance claim.

## Repeat

Linux Intel Xeon Platinum 8573C CPU, Blender 4.3.2 Cycles and Mitsuba 3.7.1 llvm_ad_rgb. Each serial worker requests two threads, 320 × 180, 16 samples, seed 101, no denoising, four Cycles bounces or Mitsuba depth five. The plate clips linear RGB to [0, 1] and applies the sRGB transfer. This checks adapter behavior only. No GPU, queue, cost, timing or capacity conclusions. Use the Lab09 renderer and OpenEXR dependencies. The [worker limits](../../lab09/limit.py) restrict sockets and resources on this shared filesystem. Only generated controls are in scope.

```sh
set -eu
out=$(mktemp -d)/trial
MI_DEPS=/tmp/deps09 PYTHONPATH=/tmp/exr09 python -B harness/r5/appearance/trial.py "$out"
cmp "$out/evidence.json" harness/r5/appearance/evidence.json
cmp "$out/pair.png" harness/r5/appearance/pair.png
python -B -m unittest discover -s harness/r5/appearance -q
```

Stop on drift or missing data. The tests challenge identity ambiguity, active mapping status and 26 readback changes across both adapters. No release capability is provided.
