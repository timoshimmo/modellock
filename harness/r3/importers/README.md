# R3 · Two pinned FX02 importer jobs

These standalone guests exercise more than the R2 projections. They operate only on the generated R1 FX02 files. The job checks exact input sizes and SHA-256 before import. Each run needs a fresh private working directory containing read-only immutable inputs, a writable temporary home and an absent `result.json`. Exclude concurrent writers because Blender reopens paths after checking them. Run with supervisor limits and denied external access. Neither job establishes containment.

| Job | Inputs | Native result | Checks |
|---|---|---|---|
| ifc_job.py | model.ifc | [1065 bytes](expected-ifc.json) | IfcOpenShell 0.8.4 tessellated both mapped benches and the pendant in metres. Six distinct IDs including all three spatial ancestors. Each solid yielded eight vertices and twelve triangles. Signed volumes were 0.48, 0.48 and 0.004 cubic metres. The benches shared Ash with the specified surface RGB. |
| fbx_job.py | model.fbx and texture.png | [2458 bytes](expected-fbx.json) | Blender 4.3.2 with bundled FBX I/O 5.12.5 imported ten objects including six meshes, 24 UV loops each, the shared occurrence pair, two-slot assignment, 2×2 linked chart, point light and 42 mm camera. No active camera, world or original layer pair survived. |

The expected reports are byte references generated natively, not independently signed fidelity certificates. Object names are unique only in these fixtures. IFC and FBX bounds use eight and five decimal places respectively for diagnostic display. UV SHA-256 covers the ordered UV layers in compact JSON. Identical UV digests cannot prove rendered texture fidelity. Camera clipping values remain in the report without tolerance. Neither output authorises promotion. No general parser, route compatibility, customer processing or redistribution claim follows.

## Replay

From repository root use `R3_NATIVE=1 python -B -m unittest discover -v -s harness/r3/importers` with Python 3.12, the locked /tmp/ml07deps wheels, Blender and the original /tmp/r1source specimens. Native replay passed all four tests including both exact byte comparisons in separate temporary directories. Without that opt-in the native test is skipped and the other three check retained evidence only.

In an isolated guest, set the job path, home and temporary directory for its image. Guest commands take no job arguments.

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONPATH=/tmp/ml07deps python3.12 -B -S /jobs/ifc_job.py
blender -b --factory-startup --disable-autoexec -t 1 --python-exit-code 1 -P /jobs/fbx_job.py
```

Run the commands in separate workspaces. Reject nonzero exits, missing or oversized results, changed inputs and unexplained differences. Preserve dissenting evidence for QA review instead of refreshing the references automatically. Host tests do not establish guest reproducibility.
