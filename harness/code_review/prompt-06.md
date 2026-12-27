# Prompt 06 · QA record

27 December 2026 · baseline 76d50ae · [results and limitations](../../docs/stage-0/ingestion/README.md). Synthetic engineering observations only. Independent human reviewer and publication approval pending.

| Trace | Expected and observed | Disposition |
|---|---|---|
| ING-FR-001/002/010, ING-QA-101/103, SEC-FR-004/010/011, SEC-QA-102/103 | 80 inert assertions matched, including header, path, archive and scanner outcomes. Two YARA controls matched. Three socket families denied. | PASS for these controls only. Security approval BLOCKED. |
| ING-FR-003, ING-QA-105 | Preserve both declared and observed variants on conflict. Declared 7500 and detected 7400 retained. | PASS for local comparison |
| ING-FR-004/005/006/009, ING-QA-104 | Rich FBX missing texture produced zero decoded dimensions. Six exact differences detected. Embedded alternative untested. | Detection PASS, fidelity FAIL, full QA scenario incomplete |
| REG-FR-001/002/008, REG-QA-101 | All 18 slots represented. One exercised. Two independent IFC cases receive no route credit. | Inventory PASS, coverage BLOCKED |
| REG-FR-009/010/011, REG-QA-102/103/104 | Missing fields, changed build and expiry hold mock publication. Geometry, material and camera comparisons diverge. No public surface. | Local controls PASS, publication BLOCKED |
| G0 and NFR-008 | Two fresh imports per case. IFC 69/69 exact checks, FBX 180/192 matched including missing-map case. | G0 BLOCKED |

Interoperability and Blender specialists exercised separate adapters. Independent QA flagged fixed version and outcome descriptions in the first report and the single missing-map attempt. Updated the report to read build evidence and compute counts. Repeated the missing-map import and checked equality. A prior full campaign produced identical normal import comparisons with new FBX hashes. Both IFC byte sets reproduced exactly. The retained campaign supersedes development runs. No geometry tolerance or eligibility policy was approved.

## Commands and results

The [replay instructions](../../docs/stage-0/ingestion/lab.md) document the equivalent portable invocation. Retained run commands from repository root follow.

```sh
python -m pip install --require-hashes --no-index --find-links=/tmp/ml06wheels --target /tmp/ml06locked -r harness/lab06/requirements.txt
ML06_DEPS=/tmp/ml06locked python -B harness/lab06/run.py /tmp/lab06d
python harness/code_review/report_06.py /tmp/lab06d /tmp/summary06d
python harness/code_review/check_prompt_06.py
python harness/code_review/check_prompt_05.py
grep -E '^[a-f0-9]{64} ' docs/product-source/SHA256-MANIFEST.md | sha256sum -c -
git diff --cached --check
```

All commands passed. Five snapshot checks verify integrity, expected failures, marker and intake results, provenance and mock publication holds. Passing regression checks include expected losses. The historical planning checker verifies 19 registered sources and the manifest covers 18 entries. Preserve the [open blockers](../../docs/governance/blocker-register.csv), especially AUD-C-02, AUD-C-05, ML-002-D5-01 through ML-002-D5-05 and PRD-003 publication decisions.
