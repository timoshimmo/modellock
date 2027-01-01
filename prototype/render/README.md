# Room CPU rendering · Prompt 13

These fixed local profiles contribute to RND-FR-002, RND-FR-003, RND-FR-008, RND-FR-011 and GEO-FR-004, GEO-FR-006–008. The reference is the [imported room](../importer/README.md). It cannot establish authoring fidelity, production approval or cloud delivery.

[The worker](worker.py) reconstructs every imported triangle in Z-up world metres and restores mesh parent links with identity transforms. An empty identity anchor carries the single imported perspective camera matrix via Blender's parent inverse field. Assigning a camera world transform directly can introduce Euler round-trip drift. The helper adds no renderable geometry. A fixed studio rig supplies ambient sky, low angled sunlight through the left window and a soft frontal fill. It makes no calibrated illumination claim.

| Profile ID | Native raster | Samples per pixel | Use |
|---|---:|---:|---|
| room-cpu-v1 | 800 × 450 | 12 | Preview, same settings as Prompt 11 |
| room-detail-v1 | 1280 × 720 | 32 | Higher-detail lab still |

Both are local diagnostics. Neither authorises Final delivery. Blender 4.3.2 Cycles CPU uses seed 1101, five bounces, AgX, sRGB display, no look, exposure 0, gamma 1 and RGB8 PNG. No adaptive sampling or Cycles denoiser. A diffuse-colour-guided bilateral compositor smooths the preview and can soften small features. The assembly uses opaque flat-shaded Principled colours converted from sRGB with roughness 0.6. No textures, displacement or procedural geometry are accepted.

## Worker contract

Both processes receive the profile ID in profile.txt and the coordinator's 64-character lowercase hexadecimal job digest in job.txt, with no newline. The coordinator passes the expected values independently to the verifier. For legacy standalone tests only, absence of profile.txt selects room-cpu-v1 and absence of job.txt selects an unbound comparison. The verifier rejects an unexpected job ID, unsupported profile, cross-profile readback or raster mismatch.

The verifier's PROFILES records pin colour management, pixel format, renderer and compositor settings, studio readbacks and a versioned material translation. The worker reads the evaluated lights and background on either side of rendering. The pinned light matrices come from a separate Blender factory scene probe with this generated room. The Blender package reports “Unknown” as both build commit and platform. The explicit executable SHA-256 identifies the tested binary and does not attest to its dynamically loaded dependencies. A different environment needs review before changing these pins.

## Verification boundary

The worker reads the Blender dependency graph before and after rendering and rejects drift. The coordinator supplies its own request bytes to [a fresh verifier](verify.py) alongside the worker capture and PNG. The verifier checks the expected fixture independently with one permitted field difference, Accent colour. The coordinator checks whether that colour was actually approved. The verifier checks scene and image digests, profile fields and PNG structure, then compares three outcomes separately.

- Geometry compares sorted IDs and parents, evaluated world vertices and ordered triangle indices including winding.
- Camera compares pose, horizontal field of view, clipping, projection type, fit, shift and depth-of-field setting.
- Appearance compares assigned material name, base colour and roughness. The comparison uses the expected binary32 shader inputs, including alpha.

Comparisons use exact JSON values with no drift allowance for this pinned import path. Missing or malformed evidence stops publication. Local matches rely on trusted scripts and filesystem. They do not independently observe Cycles internals during ray tracing, prove pixel provenance against a malicious worker, verify every shader and lighting parameter or measure artistic quality.

Run `python -B -m unittest discover -s prototype/render -q` from repository root. The [tests](test_render.py) render the original material state in a fresh worker and mutate copies of its capture. The coordinator tests cover approved tint execution.

## R1 image and evidence checks

The verifier decodes the PNG with all five scanline filters. A separate room-only diagnostic computes integer luma as `(77R + 150G + 29B + 128) >> 8`. Proposed guards require a 5th-to-95th percentile span of at least 32, at least 16 levels each covering 0.1% of pixels, at least 16 distinct scanline checksums and some horizontal variation. These local controls reject self-hashed blank images, sparse outliers and repeated gradients. An unrelated varied raster could pass. Scene correspondence, aesthetics and calibrated appearance need independent evidence.

The coordinator checks the diagnostic again before publication and during replay. A bounded cache keys immutable results by the complete raster and profile. A malformed PNG records INVALID_PNG and leaves the scene comparison unrun. A valid negative comparison records separate geometry, camera, appearance and pixel statuses in the failed attempt. The output stays private. The UI withholds the current still and its labels if download integrity fails, keeping the approval check separately scoped to the scene.

## R2 decoded reference checks

For this fixed camera, lighting, platform and renderer, [raster.json](raster.json) records SHA-256 of decoded RGB8 scanlines in display order without PNG metadata. The two R1 stills anchor sage Preview and clay Detail. R2 measures the other combinations with the same CPU worker. The original colour serves as a worker control. The app requires an approved sage, clay or blue tint.

At admission, local-report/4 binds expectedRGB to the effective Accent colour and profile. The verifier and coordinator independently decode against that key. The coordinator checks again at publication and replay. Standalone calls without a scene can test membership in the known rasters for a profile only. Pixel evidence stays separate from evaluated geometry, locked camera and material checks.

These controls deliberately fail on even a one-byte difference. CPU, Blender, sample, seed or lighting changes may require requalification. A matching raster cannot identify who rendered it, distinguish replay of identical pixels or establish artistic quality. Never update the reference merely to clear a mismatch. Inspect inputs, worker build, capture, image and approval first. Use the [matrix audit](../../harness/stage1/r2/rasters.py) to reproduce all eight CPU cells. It is read-only and has no reference update mode.

## R3 display metadata

Pixel hashes do not constrain colour management or orientation. [PNG validation](verify.py) accepts the pinned room's layout and bounded Blender text fields. It rejects unknown ancillary data, changed offsets or density, other EXIF blocks, repeated stamps and malformed date or duration strings. Text stamps have no billing, performance or custody authority. [Handoff controls](../tests/test_handoff.py) inject unchanged image data with substituted metadata.
