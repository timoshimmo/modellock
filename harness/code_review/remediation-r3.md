# R3 · 29 December 2026 validation record

Base 020c48d plus [R3 evidence index](../r3/evidence.sha256). See [decision and owners](../../docs/stage-0/remediation-r3.md). All tests use local synthetic data. No customer, licensed application operator, external processor, paid resource or GPU was used. The separate host remains pending by user direction.

## Review

The primary engineering session managed local infrastructure and integration. Separate AI engineering reviews covered BIM, geometry, platform and QA. A reviewer outside implementation challenged the VM boundary, pointed out shell short-circuit and pre-image custody gaps and recommended keeping all grades unchanged. The final supervisor splits guest checks into mandatory statements. The image builder requires a fresh root, verifies bytes before embedding and refuses unexpected generations. These reviews provide no human authorization.

The [local VM record](../r3/vm/README.md) describes paired trials and limits. Guest commissioning exposed a BusyBox absolute-path requirement, library permissions and a missing system NumPy dependency in the Blender image. Failed boots were excluded from the successful repeat counts. We fixed startup, granted read access to the filter library and copied the installed system package and runtime dependencies. The first parent-death control established process exit but left collection to host init. The retained repeat registered a child subreaper and explicitly checked the signal and collected the child. Independent host failure, hostile-model testing and third-party image approval are still open.

## Replay commands

From a clean archive of the staged tree with the locked dependencies and original private files present, run the following. The native importer test is opt-in. It is included in this review. Without the private fixtures leave R3_NATIVE unset and report the skip.

```sh
ML06_DEPS=/tmp/ml07deps R3_NATIVE=1 bash harness/r3/check.sh
/tmp/style07/bin/ruff check harness/r3
git diff --cached --check
```

[check.sh](../r3/check.sh) chains R2 through the original programme and gate checks. The 109 prior regression methods include required denials and reproduction of the historical worker failure. New tests cover four geometry methods, seven private publication methods, four importer methods and four host/guest methods. [VM execution](../r3/vm/README.md) is separate from checking saved records. R3 used R3_WORK=/tmp/r3run. No private disk image or raw export is distributed.

The following checks exercised private artifacts in addition to repository validation.

```sh
set -euo pipefail
export ML06_DEPS=/tmp/ml07deps OPENBLAS_NUM_THREADS=1
python -B harness/r2/supervisor.py /tmp/r1source | cmp - harness/r2/isolation.json
python -B harness/r2/authority/trial.py /tmp/r1render3 | cmp - harness/r2/authority/evidence.json
python -B harness/lab08/check.py /tmp/r1evidence
python -B harness/remediation/ifc/replay.py | cmp - harness/remediation/ifc/evidence.json
python -B harness/remediation/precision/replay.py /tmp/ml08archive docs/stage-0/geometry/evidence | cmp - harness/remediation/precision/evidence.json
python -B harness/r3/publication/replay_publication.py /tmp/r1render3 | cmp - harness/r3/publication/evidence.json
```

For the browser and renderer replays, use a disposable base archive as the current directory. The first command rewrites screenshots there. Compare decoded pixels separately from timing metadata.

```sh
python -B harness/lab07/browser.py
MI_DEPS=/tmp/deps09 PYTHONPATH=/tmp/exr09 python -B harness/lab10/replay.py "$PWD/renders" > harness/lab10/replay.json
PYTHONPATH=/tmp/exr09 python -B harness/lab10/compare.py /tmp/bench09b "$PWD/renders" > /tmp/r3pixels
MI_DEPS=/tmp/deps09 PYTHONPATH=/tmp/exr09 python -B harness/remediation/bridge/campaign.py /tmp/r1source/archive-fbx-r1evidence /tmp/r1evidence/lineage.json "$PWD/bridge"
cmp harness/remediation/bridge/pair.png bridge/pair.png
cmp harness/remediation/bridge/observations.json.gz bridge/observations.json.gz
```

The two Chromium viewport checks passed. Four historical RGB comparisons had zero changed channels. Cycles date and timing metadata differed. The stored ledger and geometry checker validated 38 reports and two manifests. No independent hardware evidence or production publication is claimed.

The [initial local pairs](../r3/vm/initial.json) ran without the parent-death addition. The later supervisor uses the same images and adds a guard before exec. The 300-second deadline is per guest. Wall time includes emulation and guest boot and depends on host contention. No GPU service was available. The R1 protected replay produced a byte-identical plate and observation archive. The R2 restricted inspection, receipt and R3 private publication replays matched their retained evidence byte for byte.

Both guarded pairs completed. IFC took 137.4 and 98.5 seconds and FBX took 277.1 and 176.1 seconds. Each pair overlapped. All four responses matched the native bytes and initial report digests. The guest images and checked runtime files retained the same digests across both campaigns. All 128 test methods passed with native replay enabled. No stage advancement was authorized.
