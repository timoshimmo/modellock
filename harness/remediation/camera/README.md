# E09 02–04 · R07-FBX camera oracle

**Disposition remains BLOCKED.** On 2026-12-28 UTC a fresh synthetic FX02 export from Blender 4.3.2 and io_scene_fbx 5.12.5 was inspected using [direct binary records](wire.py). This diagnostic reads the 32-bit node offsets and scalar properties of this small FBX 7400 fixture independently of Blender's decoder. The AI reviewer also wrote the earlier Blender adapter. Independent human review and broader vendor evidence remain outstanding.

| Observable | Source | FBX wire | Blender import |
|---|---|---|---|
| Selected view | View | GlobalSettings.DefaultCamera = Producer Perspective | None |
| Near plane, metres | 0.10000000149011612 | 0.09999999552965155 | 0.09999999403953552 |
| Far plane, metres | 1000 | 999.9999403953552 | 999.9999389648438 |
| Lens, mm | 42 | 42 | 42 |

The exported camera attribute connects to the camera model named View through an object-to-object link. The global default already differs from the author's active selection. This field cannot restore that selection. The test does not establish how the importer handles an explicitly matching default. Both clipping values drifted during export. The additional import drift matches rounding each wire double to binary32. UnitScaleFactor was 100 cm per file unit. No tolerance, camera verification or compatibility claim follows. Hold automatic locking and require explicit reviewed view selection. Next, compare a separately authored fixture with an explicit matching camera binding, known clipping planes and surveyed pose.

## Evidence and custody

[Observed results](evidence.json) bind the source model and companion to SHA-256, marker checks, worker and reader hashes, settings, byte offsets, camera IDs, numeric deltas and campaign record digests. FX01/02 IFC controls and FBX repeats were rerun, including the missing PNG. All five Prompt 06 audit checks passed. The two IFC controls had no comparison losses. The original FBX losses recurred. Five local diagnostic tests passed, including malformed scalar, bounds and disconnected reference rejection. These are checks on evidence, not successful ingestion gates.

Only locally generated synthetic geometry and a generated colour chart were used for internal testing. No external content or vendor distribution rights were obtained. The private scratch archive preserves this export and companion for inspection within the run. Raw bytes and private reports are excluded from Git. A later export creates a new instance. Do not transfer these hashes to it. Neither a licence custodian nor a human witness signed the run.

The [lab06 restrictions](../../../docs/stage-0/ingestion/lab.md) applied to both adapter and direct reader. The 82 controls reproduced including marker disposition and stale verdict checks. IPv4, IPv6 and Unix socket creation was denied. Shared identity and host visibility, aggregate resource teardown, production malware scanning and independent security sign-off remain unresolved. No external intake. Seventeen source application/format slots remain untested. See REG-QA-101, ING-QA-104, SCN-QA-103, AUD-C-02 and AUD-C-05.

## Replay from repository root

Use the private hash-locked lab06 wheel directory. This replay used the existing /tmp/ml07deps. Run only on the controlled Linux lab host.

```sh
set -eu
umask 077
base=$(mktemp -d)
export ML06_DEPS=/tmp/ml07deps
python -B harness/remediation/camera/replay.py "$base/raw"
python -B harness/code_review/report_06.py "$base/raw" "$base/summary"
python -B harness/code_review/check_prompt_06.py "$base/summary"
python -B harness/remediation/camera/report.py "$base" > "$base/observation.json"
python -B -m unittest discover -s harness/remediation/camera
```

Compare the new observation with this run by camera field and control disposition. The unit tests check the retained evidence. Keep refreshed results separate until reviewed.
