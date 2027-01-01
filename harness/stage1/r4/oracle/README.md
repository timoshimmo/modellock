# Atrium 01 second calculation

This read-only check covers the [R4 matrix](../../../../docs/stage-1/remediation-r4.md) rows 05, 09–12, particularly GEO-FR-008 / GEO-QA-008 and GEO-FR-011 / GEO-QA-011. Run from the repository root with Python and Pillow.

```sh
python -B -m harness.stage1.r4.oracle
python -B -m harness.stage1.r4.oracle harness/stage1/r3/run
python -B -m unittest harness.stage1.r4.oracle.test_oracle -q
```

The first command defaults to R4. Each command comparing captures exits nonzero for any difference (FAIL) or unavailable comparison (BLOCKED). MATCH applies only to the named comparison. An unreadable input adds its own diagnostic. The checker imports no prototype code and never launches Blender.

- **Fixture and consent** check fixed source, imported room, baseline, manifest and audit identities. The two recorded approvals must follow the expected sage, rollback and clay sequence for Accent. The checker binds the recorded project, proposal content, owner, scope, time window, view and revisions and recomputes each scene digest by editing only a copy of [expected.json](../../../../prototype/importer/expected.json).
- **Geometry** compares all 79 ordered IDs and parent links, 1,632 baked world vertices in Z-up metres and 2,948 indexed triangles including winding. Exact compact sorted-key JSON distinguishes integers, booleans and floats. No tolerance is applied.
- **Camera** computes horizontal field of view from the imported 36 mm sensor width and 38 mm lens. Rounding twice the arctangent of their half-width ratio to binary32 radians before converting to degrees gives 50.692352623514°. Compare this with Interior, the pinned facts, evaluated pose, projection, clipping planes, shift, focus setting and 16∶9 framing. The rendered capture omits physical lens length, so only the import lens and rendered field of view can be checked.
- **Appearance** independently converts each sRGB byte through the piecewise transfer function with decimal arithmetic and rounds to binary32. Compare opaque RGBA, object-specific material name and 0.6 roughness across all 79 meshes.
- **RGB and binding** use Pillow to verify and decode the single RGB PNG. The decoded bytes must match [R1 sage](../../r1/run/still.png) and [R1 clay](../../r1/run/detail-still.png) at 800 × 450 and 1280 × 720. Separately check PNG bytes against capture and report, the R3 profile pins, request and attempt identities, approval and scene links and the recorded report digest.

Both unmodified R3 and R4 pairs matched all seven comparisons. The mutation suite includes a substituted clay input in the sage capture with recomputed report and history links. Binding and pixels still match while appearance fails. Tests also cover missing consent, malformed evidence, geometry and camera faults, a substituted job and a rehashed pixel change. R4 requires true consent and rollback verification, integer attempts and consistent positive report and terminal diagnostics. It compares the saved image statistics to fixed R3 reference values and checks the single completion and pixel sample budget.

The inputs are trusted local archives. These checks share the recorded observations and host. They cannot establish independent capture custody, validate every history transition or PNG metadata rule, identify replay of identical pixels, measure quality, or qualify another scene or route. Human review, independent capture evidence and tolerance approval remain pending.
