# Room CPU preview · room-cpu-v1

This fixed local profile contributes to RND-FR-002, RND-FR-003, RND-FR-008 and GEO-FR-004, GEO-FR-006–008. The reference is the [imported room](../importer/README.md). It cannot establish authoring fidelity, production approval or cloud delivery.

[The worker](worker.py) reconstructs every imported triangle in Z-up world metres and restores mesh parent links with identity transforms. An empty identity anchor carries the single imported perspective camera matrix via Blender's parent inverse field. Assigning a camera world transform directly can introduce Euler round-trip drift. The helper adds no renderable geometry. A fixed studio rig supplies ambient sky, low angled sunlight through the left window and a soft frontal fill. It makes no calibrated illumination claim.

Blender 4.3.2 Cycles CPU uses 800 × 450, 12 samples, seed 1101, five bounces, AgX and RGB8 PNG. No adaptive sampling or Cycles denoiser. A diffuse-colour-guided bilateral compositor smooths the preview and can soften small features. The assembly uses opaque flat-shaded Principled colours converted from sRGB with roughness 0.6. No textures, displacement or procedural geometry are accepted.

## Verification boundary

The worker reads the Blender dependency graph before and after rendering and rejects drift. The coordinator supplies its own request bytes to [a fresh verifier](verify.py) alongside the worker capture and PNG. The verifier checks the expected fixture independently with one permitted field difference, Accent colour. The coordinator checks whether that colour was actually approved. The verifier checks scene and image digests, profile fields and PNG structure, then compares three outcomes separately.

- Geometry compares sorted IDs and parents, evaluated world vertices and ordered triangle indices including winding.
- Camera compares pose, horizontal field of view, clipping, projection type, fit, shift and depth-of-field setting.
- Appearance compares assigned material name, base colour and roughness. The comparison uses the expected binary32 shader inputs, including alpha.

Comparisons use exact JSON values with no drift allowance for this pinned import path. Missing or malformed evidence stops publication. Local matches rely on trusted scripts and filesystem. They do not independently observe Cycles internals during ray tracing, prove pixel provenance against a malicious worker, verify every shader and lighting parameter or measure artistic quality.

Run `python -B -m unittest discover -s prototype/render -q` from repository root. The [tests](test_render.py) render the original material state in a fresh worker and mutate copies of its capture. The coordinator tests cover approved tint execution.
