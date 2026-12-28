# R1 · Prompt 10 repeat and validation

28 December 2026. Reviewed ebdcd6d plus the [R1 packet](../remediation/evidence.sha256). The [decision matrix](../../docs/stage-0/remediation.md) links tests, owners and remaining risks. No commercial route, pilot or signed decision was added. Prior indexed evidence is unchanged.

The architecture and rendering work joined the import and verification experiments. Separate AI reviews covered BIM, security, scene inventory and geometry. A QA reviewer checked all six packed observations and challenged the frozen precision code. Prior contributors to IFC and FBX disclosed their involvement. The reviewer identified that the approval was historical and the first interruption control was memory-only. The final trial retained historical replay scope and added SQLite cancellation and a reopened-controller challenge. Human Product Owner and specialist sign-off remain absent.

## Checks

From a clean staged archive with the [Lab 06 dependencies](../../docs/stage-0/ingestion/lab.md) available, run the following from the root.

```sh
ML06_DEPS=/tmp/ml07deps bash harness/remediation/check.sh
/tmp/style07/bin/ruff check harness/remediation
git diff --cached --check
```

[check.sh](../remediation/check.sh) runs the planning, source, inventory, ingestion, scene, geometry, rendering, historical E09, operations and R1 checks. The initial 61 regression methods and 25 additional methods cover camera (5), IFC (4), isolation (4), precision (4), post-freeze challenges (4) and render verification (4) in separate processes. Assertions include expected failures. Passing the sibling-file test reproduces the containment defect on this host. A different security boundary requires review of the changed evidence. Never run with customer files.

The following ran separately in a disposable archive of ebdcd6d so the browser and render replay could write fresh artifacts without altering the historical packet.

```sh
python -B harness/lab07/browser.py
MI_DEPS=/tmp/deps09 PYTHONPATH=/tmp/exr09 python -B harness/lab10/replay.py /tmp/r1old > harness/lab10/replay.json
PYTHONPATH=/tmp/exr09 python -B harness/lab10/compare.py /tmp/bench09b /tmp/r1old | cmp - harness/lab10/pixels.json
```

Chromium passed both 390 × 844 and 1440 × 900 checks. Four historical synthetic render comparisons matched the earlier pixel report. Private EXRs remain outside the repository. The first review's 72 checksums are verified separately from R1.

## New runs

| Scope | Procedure and result |
|---|---|
| E01–03 | [Camera replay](../remediation/camera/README.md) repeated all five Lab 06 checks against fresh generated observations. [Containment](../remediation/isolation/README.md) recorded a failed boundary alongside successful denials. |
| E04–05 | [IFC regeneration](../remediation/ifc/README.md) matched the saved inventory byte for byte. Fresh Lab 08 replay validated 38 reports and two manifests. |
| E06 | [Precision](../remediation/precision/README.md) matched the retained labels. Running `python -B harness/remediation/precision/replay.py /tmp/r1source /tmp/r1evidence` reproduced 79 ordered route, ID, expected and actual tuples. [Separate challenges](../remediation/holdout/README.md) add seven cases. Do not count repeat captures as independent samples. |
| E07–08 | [Imported scene replay](../remediation/bridge/README.md) exercised six output-bound trials and one interrupted comparison. GPU measurements NOT_RUN. The local queue model matched its retained JSON. |
| E09 | [Consistency checks](../remediation/review.py) verify grades, requirement and QA anchors and selected evidence. The checksum list covers the R1 files except itself and links back to the prior digest list. It is an integrity snapshot without external attestation. |

Gate and blocker status must remain separate from test-run success. No waiver, approval or authenticated archive is inferred from Git.
