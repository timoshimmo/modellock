# FX02 primary view visibility

This local diagnostic binds the [R6 design](../../r6/oracle/evidence.json), [R7 imported IFC triangles](../../r7/ifc/evidence.json) and [R7 render bounds](../../r7/render/evidence.json) by digest. The camera is the separately authored proposal. No view is recovered from IFC. Changed inputs require fresh review.

[Projection](project.py) casts two-sided rays through pixel centres in a 288 × 192 raster. Origin is top left. The camera looks along +Y with Z up, a 14 mm lens, 36 × 24 mm sensor and 0.1–10 m axial clipping. One path computes ray and triangle intersections in world metres. The second intersects the original boxes with independently derived slopes and millimetre offsets. The closest unique named solid must agree. Ties or disagreements are labelled unresolved and excluded from named regions. Missing identity, invalid camera or an uncovered ray blocks the run.

[Results](evidence.json) cover 55,296 pixel centres. Bench seats and arms occupy 5,464. The rear chart occupies 20,742 and the lid 9,326. Four unresolved pixels receive no object credit. The mask digest uses C-order fixed-width 16-byte ASCII labels padded with zeros. Pixel-centre attribution cannot capture stochastic subpixel coverage or reflected contributions. This checks only the intended pinhole projection, not actual engine segmentation, topology or camera approval.

From the repository root run

```sh
python -B -m harness.r8.regions.project | cmp - harness/r8/regions/evidence.json
python -B -m unittest discover -s harness/r8/regions -q
```
