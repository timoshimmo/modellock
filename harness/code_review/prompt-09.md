# Prompt 09 · Reproduction and review

Base d1c2c61. Debian 13, Intel Xeon Platinum 8573C, four CPU equivalents by quota, 32 GiB cgroup limit. No exposed NVIDIA or DRI device or nvidia-smi. No external execution. Python 3.12.14, NumPy 2.3.5, Pillow 13.0.0, Debian blender 4.3.2+dfsg-2, libseccomp.so.2. Four requested threads, single worker. Local limits per process include 16 GiB address space, 600 CPU seconds, 64 MiB per file and a 240 s supervisor timeout. Private directories and syscall denials reduce exposure. Filesystem access remains possible. Never use untrusted inputs here.

## Replay

Use a fresh temporary root with the host dependencies above. The isolated Mitsuba process disables site initialization. Install the exact dependencies in its private search path. The first preflight exited 1 during sensor array export because NumPy was missing. The [failed row](../../docs/stage-0/rendering/preflight-failure.jsonl) precedes a fresh campaign with NumPy added. No automatic renderer retry.

```sh
base=$(mktemp -d)
python -m pip install --target "$base/mi" mitsuba==3.7.1 drjit==1.2.0 numpy==2.3.5
python -m pip install --no-deps --target "$base/exr" OpenEXR==3.3.7
MI_DEPS="$base/mi" python -B harness/lab09/run.py "$base/run"
PYTHONPATH="$base/exr" python -B harness/lab09/review.py "$base/run" "$base/review"
```

Executed with /tmp/deps09, /tmp/exr09, /tmp/bench09b and docs/stage-0/rendering respectively. Both smoke renders and all 60 comparison renders exited zero. Reprocessing the same private outputs into /tmp/replay09 reproduced runs.jsonl, metrics.json and captures.json.gz byte for byte. The captures archive maps attempt IDs to exact worker JSON strings. Raw EXRs and logs are temporary. New renders can vary with scheduling, floating-point behavior and metadata. ICC timestamps can change PNG hashes.

## Checks from repository root

```sh
python -B -m unittest discover -s harness/lab09 -q
python -B harness/lab09/operations.py | cmp - docs/stage-0/rendering/operations.json
/tmp/style07/bin/ruff check harness/lab09
python -B -m unittest discover -s harness/lab08 -q
python -B harness/lab08/check.py docs/stage-0/geometry/evidence
```

16 lab tests passed, simulated operations matched, lint passed, 26 geometry tests passed and 38 existing reports checked. Separate geometry code challenged missing and changed evidence. Two AI reviewers graded the unlabeled previews separately. See [findings and open approvals](../../docs/stage-0/rendering/README.md). These checks establish neither human sign-off nor E06 eligibility.
