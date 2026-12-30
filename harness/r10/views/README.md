# R10 · Five paired Quick Preview controls

[Unfiltered comparison](raw.png) and [separate filtered study](filtered.png) show Cycles 4.3.2 on the left and Mitsuba 3.7.1 llvm_ad_rgb on the right. Rows follow this table. Each tile is 640 × 360. This is one unscored pass of the proposed [Quick Preview protocol](../../../docs/stage-0/benchmark.md). It investigates RND-FR-001, RND-FR-002 and RND-FR-003.

| Row | Original generated input | Diagnostic limit |
|---|---|---|
| FX01 | Five neutral steps, floor and back plane. First pair doubles as CPU smoke. | Authored projection only. |
| FX02 | [R7 IFC triangle binding](../../r7/assurance/bind.py) with generated sRGB chart and linear roughness map. | Same 14 mm horizontal field of view, 16:9 vertical crop compared with R8. No imported view. |
| FX03 | Colonnade with rear laths, constant sky and distant warm point source. | The point is a finite-distance proxy. No calibrated sun, atmospheric model or regional scale. |
| FX04A | Four point sources, 32 walnut ribs, inset metal artwork and eight drawers. | Solid swatches. Large texture and memory stress still open. |
| FX04B | Same meshes and light setup from a translated camera. | Fresh processes check distinct outputs and job identities. Warm cache behaviour untested. |

[Omitted caster](caster.png) shows Cycles above Mitsuba. Left includes the block entirely behind the camera. Right removes just that block in a separate challenge. A changed render establishes a contribution but cannot isolate indirect light from shadow. Never use the challenged job as the approved scene. The [glass test](../glass/README.md) checks a separate reflected contributor.

## Evidence and limitations

[Generator](scenes.py) uses metres, Z up and +Y forward. [Launcher](run.py) pins R7 worker sources and adds local lights or a constant world where required. It freezes sorted job hashes before rendering and shuffles engine order within each pair with seed 10. Each engine runs with two threads and a fresh private directory under [Lab09 limits](../../lab09/limit.py). Each uses seed 710, 16 samples, box reconstruction, fixed exposure and no adaptive sampling. Four Cycles bounces and Mitsuba depth five approximate equivalent path limits. BSDF implementations and random sequences differ. Instances are generated in memory. No untrusted assets, third-party scene content or network rendering.

[Report](report.py) checks post-run inputs, version, pose, clip, horizontal field of view and evaluated vertices, faces, UVs and assignments. Worker readback must remain identical before and after. UV coordinates authored as 0 or 1 are explicitly represented as floats for comparison. Object identity and active view in each worker are local. No independent verifier, live shader attestation or imported camera authority is implied.

[Measurements](evidence.json) include ordered jobs, worker hashes and SHA-256 of decoded interleaved little-endian linear RGB half floats. EXRs remain local. The plates carry an sRGB chunk. Compare the unfiltered renders after the R8 per-channel curve x/(1+x), x = 128 times linear RGB, and sRGB encoding. The separate colour-only HDR OIDN arm uses the same transform after filtering. [CPU binding](denoise.py) adapts R8 dimensions. Gap is absolute difference between engine display channels. Change compares each frame before and after filtering. Neither is error against a known truth. No score, production preset or winner follows.

[Usage](usage.json) records elapsed seconds and peak child RSS in KiB per fresh batch, including startup but excluding postprocessing. Background tests competed for CPU. One run cannot estimate latency tails, GPU behaviour, queues or billed cost. Two human reviews, calibrated lighting, full asset stress, repetitions and the Final arm remain open.

## Reproduce

From the root with the [R8 dependencies](../../r8/quality/README.md) run in Bash

```sh
set -eu
export MI_DEPS=/tmp/deps09 OPENBLAS_NUM_THREADS=1
export OIDN_LIB=/tmp/b4/deps/bpy/lib/libOpenImageDenoise.so.2
work=$(mktemp -d)
python -B -m harness.r10.views.run "$work/jobs"
PYTHONPATH=/tmp/exr09 python -B -m harness.r10.views.report "$work/jobs" "$work/report"
for f in raw.png filtered.png caster.png evidence.json; do
    cmp "$work/report/$f" "harness/r10/views/$f"
done
```

New timing and memory will vary. Preserve any mismatches for review.

## First observations

On the Xeon Platinum 8573C host, mean absolute channel differences across engines in 8-bit display units were as follows.

| View | Unfiltered | Filtered |
|---|---:|---:|
| Neutral steps | 7.28 | 3.07 |
| IFC room | 12.62 | 3.42 |
| Exterior | 7.52 | 4.08 |
| Interior A | 13.86 | 4.11 |
| Interior B | 13.28 | 4.14 |

The omitted caster changed unfiltered channels by 2.97 on average in Cycles and 3.06 in Mitsuba. The first collection assumes trusted private folders. After that collection, replay pins the decoded frame and job against the frozen evidence before filtering. These hashes detect later swaps but cannot independently authenticate the original capture. Missing pins or changed frames require separate investigation.
