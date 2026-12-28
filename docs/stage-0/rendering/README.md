# Prompt 09 · Rendering and cloud GPU feasibility

**Keep Cycles as the visual reference for the next trial and Mitsuba as the speed challenger. G2 remains open.** For the same five 640 × 360 views at 16 samples per pixel, Mitsuba finished sooner on average in every view. Cycles had lower variation across seeds in every view. Neither has demonstrated the time or cost to reach an approved quality target.

| CPU screen | Mean preview wall time | Mean CPU seconds | Highest preview RSS | Interior noise |
|---|---:|---:|---:|---:|
| Blender Cycles 4.3.2 | 6.90 s | 18.37 | 295 MiB | 0.0312 |
| Mitsuba 3.7.1 | 3.27 s | 8.75 | 540 MiB | 0.0694 |

Means weight the five views equally, with three runs each. See [all 20 cohorts](results.md), [raw attempts](runs.jsonl), [worker captures](captures.json.gz), [metrics](metrics.json), [reproduction and QA](../../../harness/code_review/prompt-09.md), [adapter proposal](../../architecture/adr/ADR-010.md) and [queue and costs](operations.md). This is an unverified local exercise under [E07 and E08](../benchmark.md). No product requirement changes status.

## Appearance evidence

![FX02, Cycles left and Mitsuba right](plates/FX02.png)

Both [graphics](review-a.md) and [architectural](review-b.md) AI reviewers scored the seed 101 PNGs separately with engine labels hidden. Each rated Cycles 2 and Mitsuba 1 for detail/noise in every view. The interior shows why this matters. Bright speckles obscure differences between the four gold samples, particularly on the right. The same instability affects the grid highlights. One reviewer implemented the Cycles adapter. Independent human assessment with calibrated references remains required.

| Synthetic control | Intent and limits | Left | Right |
|---|---|---|---|
| [FX01](plates/FX01.png) | Neutral piers, directional shadow and contact detail. No UV reference | Mitsuba | Cycles |
| [FX02](plates/FX02.png) | Slatted room, indirect illumination, furniture and metallic roughness 0.08–0.80. No glass | Cycles | Mitsuba |
| [FX03](plates/FX03.png) | Distant skyline, battens and off-axis caster. Point and constant environment approximate daylight | Mitsuba | Cycles |
| [FX04a](plates/FX04a.png) | 97 boxes, 12 point lights, repeated grain and varying gloss | Mitsuba | Cycles |
| [FX04b](plates/FX04b.png) | Second fixed perspective on the same grid, rebuilt from scratch | Cycles | Mitsuba |

Adjudication retains both scorecards. Treat FX01 UV as unexercised. Where reviewers differ by one grade on material, light or colour, retain the lower grade for follow-up. Grain obscures shadow and hue judgments. Repeated wood bands follow the recipe and cannot establish a mapping error. Retest on UV charts, grey and colour patches and a roughness ladder with fixed exposure before changing material mappings.

## Reproducible protocol and deviations

The [recipe](../../../harness/lab09/fixtures.py) creates original synthetic substitutes for the planned corpus classes. No imported files, external maps or customer assets. Each pair gets identical hashed JSON and, where needed, one generated 1024² sRGB texture. Large distinct texture sets, instancing, HDRIs and true solar lighting remain untested. These workers accept trusted lab inputs only.

- Right-handed metre coordinates, Z up, perspective with horizontal field of view, square pixels and locked eye/target. UVs follow increasing world axes with one tile per metre and image origin compensation. Opaque principled shaders take linear RGB or bilinear sRGB base colour, scalar roughness and metallic. White uniform environment and isotropic points use power divided by 4π for Mitsuba intensity.
- CPU RGB paths, box filter, fixed samples, no denoising or adaptation. Cycles uses four bounces and Mitsuba path depth five. Depth conventions, sampling sequences, clipping defaults, texture filtering and BSDF implementations can differ. Equal seeds do not synchronize paths.
- One fresh process at a time. A smoke pair precedes 30 pairs shuffled with seed 902, including engine order randomization. Seeds 101, 202 and 303 exercise a diagnostic 320 × 180 draft at 4 samples and Quick Preview at 640 × 360 at 16. The draft replaced the planned 1920 × 1080 at 128 samples to bound CPU work. Final, Review and Interactive presets remain unqualified. No warm cache or concurrent measurements.
- Both emit private half-float RGB OpenEXR. Check finite values, shape, type and pixel aspect. Assume scene-linear sRGB primaries, clamp to [0,1], apply the sRGB transfer function and round to 8 bits for ICC-tagged PNG pairs. Raw rows include mean linear luminance and fraction of channels above one. Highlight clipping, EXR chromaticities, alpha, HDR delivery and embedded history still require qualification. Preserve original linear files in any qualification trial.
- Wall time spans worker launch to exit including startup and teardown. Preparation covers native scene construction and diagnostic capture. File parsing, texture generation, queue wait, independent verification and delivery are excluded. Cycles writes during render. Add Mitsuba write time for comparison. CPU and peak RSS come from Linux wait4. Stills/hour extrapolates serial worker time only. Three observations per cell cannot support the planned P50/P95 minima of 30/100.
- Noise is the square root of mean per-channel sample variance across displayed seeds. Paired MAE compares the two linear seed means after display conversion. It includes systematic differences and noise. Neither measures accuracy against ground truth.

## Assurance and remaining decisions

All 62 attempts matched object IDs, axis-aligned bounds and camera pose/FOV in the [independent diagnostic](../../../harness/lab09/verify_boxes.py). Worst absolute component errors were 2.29e-7 m for bounds, 1.91e-7 m for eye, 1.85e-7 for basis and 4.33e-6 degrees for FOV. Diagnostic margins are 1e-5 m, 1e-6 and 1e-4 degrees. Bounds cannot prove topology, internal geometry, UVs or actual ray projection. No source import audit, protected mesh or full [Lab 08](../geometry/README.md) verification exists here. **Zero images qualify for delivery.**

Before G2, test missing maps and rights, stale caches, physical UV units, normals and tangent conventions, opacity, transmission/IOR, emission, UDIM and displacement rejection on protected scenes. Require explicit unsupported-property errors. Record approved overrides and preserve originals. Freeze visual targets and a sampling ladder before comparing time to quality. Keep PRD 007/008 D5 decisions and AUD-C-06 open.

Blender ran headlessly with auto-execution disabled. Review [GPL obligations](https://www.blender.org/about/license/) for bpy integration, distributing worker images, corresponding source and notices. [Mitsuba](https://github.com/mitsuba-renderer/mitsuba3/tree/v3.7.1) and [Dr.Jit](https://github.com/mitsuba-renderer/drjit/tree/v1.2.0) report BSD licences. Retain required notices and audit bundled dependencies, codecs, drivers and runtime terms before packaging or unattended hosting. Process separation alone does not settle rights. Require explicit cloud processing and review-image rights for each texture, model and environment. No engine binaries are included.

## GPU and cost boundary

No GPU device was exposed and no paid resource was authorized or created. GPU time, VRAM, driver compatibility, measured cost per accepted still and provider ranking are unknown. The [simulation](operations.md) gives USD 0.010776 per preview and 0.152046 per final at hypothetical 80% utilization and ten retries per hundred accepted images. Actual cost ceilings require Product and Finance approval.

After comparable protected adapters and written authorization, test matched single-L4 AWS G6 and Google Cloud G2 hosts under the [trial limits](../benchmark.md) and [ADR-014](../../architecture/adr/ADR-014.md). Pin region, SKU, driver and price sheet. Measure boot, warm reuse, peak VRAM, queue delays, cancellation loss, accepted throughput and reconciled invoices. Cap screening at 128 attempts, then at most 48 additional attempts if paired memory fits. Stop on missing telemetry, budget risk or evidence loss. Verify teardown. Defer provider, memory margin, concurrency and warm-pool selection until then.
