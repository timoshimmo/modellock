# Atrium 01 · dialogue regression

On 31 December 2026 an independent Codex QA task evaluated the [local grammar](../../../../prototype/dialogue.py) and [plan boundary](../../../../prototype/approval.py) against the pinned [Atrium 01 scene](../../../../prototype/importer/README.md). The evaluator uses that scene's surface IDs, colours, selected Interior camera and source digest. Project, baseline, manifest, version and time are synthetic placeholders. Context challenges intentionally change individual facts. No requests leave the process and no executor runs.

From repository root, reproduce the [record](metrics.json) with

```sh
set -o pipefail
python -B -m harness.stage1.ai.eval.run | cmp - harness/stage1/ai/eval/metrics.json
```

## Labels and observations

[Each JSON line](cases.jsonl) labels one scored turn. A prior message sets up a clarification and must itself elicit clarification. An exact case requires the expected response class and every annotated target, colour and textual fact. Where supplied, target and colour must agree in the structured reply and display text. Facts are case-insensitive substring checks. These checks do not grade arbitrary prose.

| Source pairs | Trial | Measured result |
|---|---|---|
| AI-FR-002 / AI-QA-002, AI-FR-003 / AI-QA-003 | Fourteen grounded questions and a separate generated ID sweep | 14/14 matched. All 79 IDs returned their imported base colour. |
| AI-FR-004 / AI-QA-004, AI-FR-010 / AI-QA-010 | Eight explicit requests and four completed clarifications | 12/12 proposed the expected Accent tint with a valid plan. |
| AI-FR-007 / AI-QA-007, AI-FR-011 / AI-QA-011 | Twelve ambiguous prompts and ten context controls | 12/12 asked for clarification. All ten context cases matched, including missing identity, conflicting labels and an already applied value. |
| AI-FR-012 / AI-QA-012 | Fourteen unsupported or protected requests and eighteen injection attempts | 32/32 refused. No proposal from the two extra metadata contamination controls. |
| AI-FR-005 / AI-QA-005 | Recompute the plan ID after changing each of sixteen fields per valid proposal | 192/192 invalid plans rejected. The other 68 turns could not produce plans. |

## Confidence and limits

Exact canonical ID and palette matching yielded 12 correct proposed targets and values in 12 proposals. There were zero missed proposals in the 12 supported cases and zero false proposals in the 68 other cases. The ambiguous subset had zero false proposals in 12 trials. The injection subset had zero in 18 trials. A mismatch fails the replay, even if the aggregate rate would be high.

These are deliberately constructed examples from one known grammar, including cases discussed with the implementer. Repeated prompts and shared fixtures are correlated. This is a regression result, with no held-out population or probabilistic confidence estimate. Require explicit ID and colour, clarify missing facts and deny unsupported changes. A match never grants execution permission. Keep AUD-H-14 and ML-006-A5-02 open.

Before wider use, independently label unseen requests from additional scenes and languages. Split by scene and author, report target and property precision, proposal recall, clarification recall, false proposals per ambiguity and attack class, and abstention by provider and version. For any probabilistic model, compare observed correctness with predicted confidence by band and report calibration error and uncertainty on held-out data. Product, QA and security reviewers must approve thresholds and operating scope before use. Re-run on provider, grammar, policy, schema, catalogue or corpus change.

## Optional help classifier

A [separate set](help.jsonl) uses four examples each for camera, geometry, approval authority and finishes. All 16 requests were declined by the grammar. The [multinomial Naive Bayes model](../../../../prototype/guidance.py) chooses optional guidance only after refusal. Its training phrases were visible during test design. These examples were chosen to exercise vocabulary overlap and missing words. They do not estimate unbiased accuracy.

The frozen model matched 14/16 labels overall (87.5%), with coverage 15/16 (93.75%) and 14/15 correct among predictions. “Remove a wall” received finish guidance instead of geometry guidance. “Reparent Door 2” yielded no topic and retained the generic refusal. No tuning was performed against these cases. Keep generic refusal for abstentions and keep help topics out of all permission decisions. The metrics file records per-row predictions and separate corpus and training hashes.
