# R12 · Frustum boundary witnesses

GEO-FR-003 / GEO-QA-003 and GEO-FR-004 / GEO-QA-004 remain open. This deterministic diagnostic binds the [R10 FX02 Blender FBX camera records](../../r10/camera/README.md) and [R11 rendered label controls](../../r11/camera/README.md) by SHA-256. No new import, active camera assignment, rendering or tolerance is implied.

## Findings

The three staged cameras reproduced every source label at the R11 diagnostic resolution. Nevertheless, for each case the [recorded witnesses](evidence.json) show changes in continuous frame membership at all six boundaries, both on import and after staging. The 72 entries cover three cases × two comparisons × two projection models × six boundaries. They are deliberately constructed counterexamples. They do not estimate error frequency, prove a changed room vertex or predict visible pixel changes. Some points fall outside the room. Customer delivery remains blocked.

## Calculation

[Witness generator](witness.py) interprets decoded binary64 observations as exact fractions. It inverts the recorded camera-to-world transform without assuming an orthonormal rotation. World coordinates are metres. The camera looks down local −Z. Two separate models test the full motion, including pose.

- **Matrix** uses the recorded homogeneous perspective transform. Depth is inside for −w < z < w.
- **Settings** reconstructs the ideal frustum from lens, sensor, fit, lens shift, raster scale and pixel aspect. With display aspect A and selected sensor size S, the scales for horizontal and vertical fit are (1, A) and (1/A, 1). Each projected component uses its scale times (2 × lens × coordinate / S − 2 × shift × depth). Depth uses the declared near and far limits.

Both models restrict continuous XY bounds using Blender's bottom-left normalized crop, mapped from [0, 1] to [−1, 1] before multiplication by w. No integer raster snapping or visibility test is performed. Neither model infers active selection. Only the pinned perspective cases are in scope.

For each boundary, intersect its two observed half-space planes with the same line in world space. For left/right and bottom/top use source horizontal and vertical lines at two metres depth. For near/far use the source optical axis. Test the midpoint of the two line intersections after rounding its world coordinates to binary64. Require strictly opposite classification on the challenged plane and strictly positive margins on all others. A coincident intersection provides no witness. Absence of a witness cannot establish equal views. The [tests](test_witness.py) also isolate stale projection, stale settings, shift, pixel aspect, cropping, invalid data and equal-frustum raster scaling.

Run from the repository root with Bash and Python 3.12.

```sh
set -o pipefail
python -B -m harness.r12.geometry.witness | cmp - harness/r12/geometry/evidence.json
python -B -m unittest discover -s harness/r12/geometry -q
```

Independent full-resolution camera custody and route-specific precision review remain pending. Renderer arithmetic and the exact recorded-number models may disagree near boundaries.
