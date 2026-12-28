# MODELLOCK · Geometry Assurance Prototype 0.8.1

**Stage 0 engineering evidence · 28 December 2026 · G1 blocked.** The Strict Render prototype preserved the protected scene through a scoped tint and a successor restore. It detected the labelled geometry and camera changes in the main synthetic corpus. **Small intentional edits escaped the proposed numeric limits** in separate boundary tests. No customer scene or cloud output has been verified.

[Technical specification](specification.md) · [Comparator benchmark](alternatives.md) · [QA and reproduction](../../../harness/code_review/prompt-08.md) · [Implementation](../../../harness/lab08) · [Evidence index](evidence/summary.json)

## What changed in an evaluated scene

Blender 4.3.2 reopened the same generated FBX and relative texture in three separate restricted processes. The [dependency graph observations](evidence/evaluated.json) compare ten occurrences against the canonical input. Colour comparisons use the plain import as reference.

| Trial | Observed change on UnitA | Other occurrences |
|---|---|---|
| Plain import | 8 vertices, 6 polygons. No measured difference. | Unchanged |
| Object-specific tint | Only the selected material colour changed. 8 vertices, 6 polygons. | Unchanged, including the instance sharing the mesh |
| Deliberate bevel | 56 vertices, 54 polygons. Vertex, face and material-slot sequences changed. | Unchanged |

The modifier was introduced directly into a disposable challenge copy. The approval path permits only a tint or restoration. The [ledger](evidence/lineage.json) records 0 → 1 → 2, with one tint at revision 1 and an empty overlay at revision 2. Replaying the request returned the original child. The approved tint affected neither the protected assignments nor locked camera data. The local Blender check reproduced that operation independently. A full evaluated renderer capture with output binding remains outstanding.

## Labelled comparisons

[33 FBX cases](evidence/fbx.runs.json) cover M01–M24 with variants. [Five IFC cases](evidence/ifc.runs.json) exercise a standalone IFC4 control. Counts use a prohibited change as positive. Each case was replayed deterministically. Repeats do not increase the sample size.

| Input and dimension | TP | TN | FP | FN | Blocked | False positive rate | False negative rate |
|---|---:|---:|---:|---:|---:|---:|---:|
| FBX geometry | 13 | 13 | 0 | 0 | 7 | 0/13 | 0/13 |
| FBX camera | 9 | 20 | 0 | 0 | 4 | 0/20 | 0/9 |
| FBX appearance | 0 | 28 | 0 | 0 | 5 | 0/28 | unavailable |
| IFC geometry | 2 | 2 | 0 | 0 | 1 | 0/2 | 0/2 |
| IFC camera | 0 | 0 | 0 | 0 | 5 | unavailable | unavailable |
| IFC appearance | 1 | 3 | 0 | 0 | 1 | 0/3 | 0/1 |

All 38 planned cases ran. No unknown case received a binary decision in the affected dimension. Blocked results are excluded from both rates. The approved tint is a permitted appearance change. The IFC fixture has no camera. The FBX camera comparison locks recorded fields only. The import already lost its active binding, world colour and view layers and showed clipping drift. The known null framing value cannot establish a final matched view.

## Why the thresholds remain open

The [separate sweeps](evidence/summary.json) introduced three nonzero changes for each limit and route. For each route, two of three linear changes went undetected at and just below the coefficient limit. One of three translations went undetected at half the position limit. In each translation trial the nominal equality change rounded slightly above the limit. These are intentional changes measured against an exact-change oracle. Do not combine these sensitivity probes with the main counts. The [three-method challenge](benchmark.json) also exposes errors from vertex renumbering and numerical radius choices.

Keep the profiles provisional. Require broader independent source lineages, reviewed tolerances, known-loss handling, signed custody, a real job capture and formal decisions before G1. See [release gates](../../governance/release-gates.md), [open blockers](../../governance/blocker-register.csv) and [ADR-008](../../architecture/adr/ADR-008.md). No compatibility upgrade follows.
