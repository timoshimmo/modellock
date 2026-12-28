# Stage 0 exit · BIM and parser security

**Hold G0 and Stage 1.** Baseline `5a28c45`, replay 2026-12-28 14:36 UTC. This AI reviewer authored the FBX adapter in Prompt 06. The fresh replay checks reproducibility but supplies neither an independent implementation nor human sign-off. See the [original matrix](../../docs/stage-0/ingestion/evidence/matrix.csv) and [containment scope](../../docs/stage-0/ingestion/lab.md).

## Replay evidence

The following commands ran from repository root with private scratch. The directory is ephemeral. Each replay regenerates its inputs.

```sh
set -eu
umask 077
base=$(mktemp -d)
python -m pip install --require-hashes --only-binary=:all: --target "$base/deps" -r harness/lab06/requirements.txt > "$base/install.log"
ML06_DEPS="$base/deps" python -B harness/lab06/run.py "$base/raw"
python -B harness/code_review/report_06.py "$base/raw" "$base/summary"
python -B harness/code_review/check_prompt_06.py "$base/summary"
python -B harness/code_review/check_prompt_06.py
sha256sum /usr/bin/blender
```

Both suites passed 5/5 integrity and reporting checks. All 82 distinct screening and marker controls returned the expected disposition. Blender SHA-256 matched the lab record. Each case gave identical observations on two imports of the same bytes. The normalized comparison below retains settings, residuals, dimensions, losses, safety observations, software and registry dispositions.

```sh
python -B - "$base/summary" <<'PY'
from pathlib import Path
import csv, json, sys
def normal(root):
    files = {p.name: json.loads(p.read_bytes()) for p in root.glob("*.json")}
    for key in ("utc", "observations", "summaries"):
        del files["index.json"][key]
    for name in ("fbx-FX01.json", "fbx-FX02.json"):
        case = files[name]
        del case["repeat_sha256"]
        del case["inputs"]["model.fbx"]["sha256"]
        del case["marker_checks"][0]["sha256"]
        for mode in ("import", "missing"):
            if mode in case:
                del case[mode]["metadata"]["sha256"]
    with (root / "matrix.csv").open() as stream:
        files["matrix"] = list(csv.DictReader(stream))
    for row in files["matrix"]:
        del row["Test date"]
        if row["route_id"] == "R07-FBX":
            del row["File SHA-256"]
    return files
assert normal(Path(sys.argv[1])) == normal(Path("docs/stage-0/ingestion/evidence"))
PY
```

Normalized comparison passed. Both IFC files and PNG matched prior hashes. FBX bytes differed across exports. Preserve new instance identities and never claim byte-equivalent FBX regeneration.

| Case | Exact matches | New model SHA-256 |
|---|---|---|
| IFC FX01 | 29/29 | `61cba8453606a98f97ffff910a6bffd4d062073ffbab789b2d9fda89181b3e17` |
| IFC FX02 | 40/40 | `3e41b94059281f2be8e6c87ac41c4c48be8726586770972c39fa1511431e1f90` |
| FBX FX01 | 56/58 | `53875f04eccb601f661a8a75af2194b338a41158195c5a5333050e393b854285` |
| FBX FX02 | 63/67 with PNG, 61/67 without | `e6e89b0a06318a0bca412c3173323d9af8911593dd49ebefbde8a6d3ea0eb2d6` |

## Findings and smallest next checks

- **Route coverage fails.** REG-FR-008, REG-QA-101 and AUD-C-02. Nine applications and 18 slots are recorded. Only Blender FBX was exercised. No independently demonstrated unavailable routes. IFC controls share IfcOpenShell for generation and inspection. Obtain a rights-cleared, exact-build Bonsai IFC export with known dimensions and compare using independent source facts. Continue per outstanding route.
- **Fidelity fails.** ING-FR-006, ING-QA-104 and ING-FR-009. Both FBX fixtures lost world colour and layer names. FX02 also lost the active camera and changed clipping values. Missing PNG produced a zero-size placeholder. Compare one FX02 wire record against an independent reader and camera oracle before assigning cause. Keep delivery and publication blocked pending approved severity and profile rules.
- **Rights are limited.** REG-FR-011 and ML-003-D5-04. Generated controls and the synthetic chart justify local lab replay only. Original application files, third-party fixture permissions, redistribution clearance and independent custody are absent. Obtain per-instance rights, settings, archived bytes and dated operator attestation before extending coverage.
- **Restricted experiment only.** ING-FR-002, SEC-FR-004, SEC-FR-010 and AUD-C-05. IPv4, IPv6 and Unix socket creation were denied. Per-process resource limits and YARA marker checks reproduced. Shared host identity and filesystem, missing aggregate quotas, scanner freshness and containment review prevent external intake. Security should independently witness denied host access, egress, aggregate budget termination and cleanup plus stale-scanner denial on inert controls inside a disposable isolated worker before any external input.
