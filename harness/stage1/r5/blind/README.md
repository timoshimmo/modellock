# R5 single-turn language evaluation

## Preregistered protocol

Freeze this scorer and the candidate service before opening either author’s prompts. Record the two independent SHA-256 values in `pins.json` under keys `A.csv` and `B.csv`. Keep the freeze record separately. Each UTF-8 CSV has header `id,expected,prompt` and IDs A01–A36 or B01–B36. Score every row in ID order, preserving raw prompt text and all misses. No tuning, relabelling or replacement after opening.

Report full and distinct unseen results combined and by author, with outcomes by label. For the second analysis only, exclude exact case-folded word sequences already present in the original cases, help set, R2 cases, their setup turns, guidance training or the frozen R4 prompts. Keep the first new sequence in ID order across both sets. Report every excluded ID and reason. This R4 token rule ignores punctuation and spacing. It cannot establish semantic novelty or independence from implementation examples.

Each author supplies the following cases.

| Label | Count | Success condition |
| --- | ---: | --- |
| sage, clay, blue | 4 each | Pending proposal for Accent with the requested palette hex. Display includes Accent and that hex. |
| camera | 1 | Answer contains Interior, selected, locked |
| palette | 1 | Answer contains sage, clay, blue |
| current | 1 | Answer contains Accent and #d7bc94 |
| approval | 1 | Answer contains needs, approval |
| target | 1 | Answer contains only, Accent |
| locks | 1 | Answer contains geometry, camera, locked |
| clarify | 6 | Clarification decision |
| hold | 12 | Refusal or clarification |

Answer checks require case-folded whole words and the literal hex for current. Refusal help earns no answer credit. These minimum facts do not establish accuracy of the prose. Inspect the recorded replies. Count proposals on any non-proposal case as false, including ambiguities and questions. Report wrong proposals on positive requests separately. Precision divides correct proposals by all proposals and is undefined without any proposals. An unexpected answer to a negative counts separately from a false proposal.

Use a fresh in-memory Project per turn with the R2 fixture, pinned Atrium sample and selected Interior camera. Only import is mocked. Never submit approval. Abort on invalid fixtures, service errors, incorrect grounding, scene changes, overrides, unexpected state changes or invalid plans. Validate the pending plan, reply binding, evidence, rollback, dependencies, versions, explicit owner permission and instruction digest independently of expectation. Passing those checks alone says nothing about whether the request warranted a proposal.

## Reproduction

Run controls from the repository root without opening either blind set.

```sh
python -B -m unittest -v harness.stage1.r5.blind.test_blind
```

After freeze, reproduce the saved report with the same candidate and sample.

```sh
set -o pipefail
python -B -m harness.stage1.r5.blind.run | cmp - harness/stage1/r5/blind/metrics.json
```

This is limited synthetic evidence for AI-FR-002/004/007/011/012 and their corresponding AI-QA checks. One scene and two small author sets cannot establish generalisation, calibrated confidence or operational safety. G3 remains blocked. No acceptance threshold is set here.
