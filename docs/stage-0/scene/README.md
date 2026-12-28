# MODELLOCK · Stage 0 scene prototype

**28 December 2026 · Prompt 07 · provisional 0.7.0.** The prototype translates controlled IFC4 and binary FBX 7400 observations into a single read-only contract. The internal graph retained the full snapshot in both controls. The [OpenUSD experiment](comparison.md) changed some vertex values and omitted application semantics. Keep the internal snapshot as the lab authority pending [ADR-006 review](../../architecture/adr/ADR-006.md).

[Contract and dictionary](contract.md) · [Machine schema](../../../harness/lab07/schema.json) · [Coordinate tests](coordinates.md) · [Replay results](replay.json) · [Equivalent solids](paired.json) · [QA and reproduction](../../../harness/code_review/prompt-07.md)

## Inspect the FBX scene

From the repository root run `python -m http.server 8070 --bind 127.0.0.1 --directory harness/lab07` and open [the inspector](http://127.0.0.1:8070/viewer.html). Select a mesh or hierarchy entry, drag to orbit, choose the named camera pose, then use Fit to return. The blue highlight belongs to the viewer. The full occurrence and revision appear under Scene identity.

[Phone capture](phone.png) · [Laptop capture](laptop.png)

![Laptop inspector with the selected shared box and import warnings](laptop.png)

The neutral display uses convex FX02 faces, a software depth buffer and approximate framing. It has no authority to change source visibility, save a camera or verify a render. The camera object survived import but its active binding did not. Source world colour and view layers also changed. Warnings remain attached to the scene.

## What the tests establish

- The [IFC](../../../harness/lab07/ifc.json) and [FBX](../../../harness/lab07/scene.json) snapshots describe **different** FX02 scenes. Each retains its own digest, source references and import losses. All five cases, including the withheld PNG, repeated in fresh workers. Rebuilding from the same observation produced identical bytes. Changing only the run ID changed the baseline digest and retained scene data.
- Reconstructed IFC bounds matched the lab's rounded audit bounds. The largest FBX difference between original worker world vertices and recomputed local-to-world positions was 2.232 × 10⁻⁷ m. This measures arithmetic at the adapter boundary, separately from [authoring round-trip loss](../ingestion/README.md).
- Separately, two boxes with common analytical dimensions 1.2 × 0.5 × 0.8 m were authored through both paths. The second was rotated 90°. Predeclared GUID-to-lab-ID pairs had at most 9.895 × 10⁻⁸ m nearest-corner displacement and 2.623 × 10⁻⁸ m³ absolute volume difference. Correspondence was one-to-one without fitting. IFC used 12 triangles and FBX six quads per solid. Similar bounds alone cannot establish identical topology, semantics or a transferable approval.
- These are partial, locally authored controls. The Blender route and standalone IFC generator supply no new vendor coverage. FX03 is represented by a large site offset, FX04 by a limited multi-camera control, FX05 by missing and opaque data and FX06 by analytical landmarks. Full stress, real application and independent holdout evidence remain open.

**G0 and G1 remain blocked.** All snapshots are lab candidates. No approved geometry tolerance, public compatibility, secure production ingestion, AI execution, renderer choice or Stage 1 approval follows. Technical Lead and Product must review the contract with architecture, BIM, geometry and QA. Track AUD-C-03, ML-A10-03 and ML-004-D5-01 through ML-004-D5-04 in the [blocker register](../../governance/blocker-register.csv).
