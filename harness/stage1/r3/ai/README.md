# Grounded dialogue regression • R3

AI-FR-004/006/011/013 • scope limited to the imported Atrium 01, English ASCII and a single tint.

| Measure | R2 | R3 |
|---|---:|---:|
| [Original labelled decisions](original.json) | 80/80 | 80/80 |
| [Additional service decisions](service.json) | 40/46 | 46/46 |
| Correct proposals in the service set | 7/10 | 10/10 |
| False proposals among 36 other cases | 0 | 0 |
| Optional refusal help in the service set | 11/16 | 11/16 |

The six [known misses](../../r2/ai/cases.csv) informed development. G4 asks about an exact object's colour. P5 and P6 express a preference for one finish. F3 supplies a colour after a named-target clarification. A6 and A7 remain ambiguous. The tests retain the original labels and verify that no previously correct case changed. These are development results. They do not estimate performance on unseen language or scenes.

The grammar and approval policy are both version 2. The service recomputes replies from trusted state and validates the consent scope separately. An accepted phrase still produces only a pending plan. A follow-up like “Use sage” works only after an immediately preceding clarification that named Accent and omitted the colour. A question or unrelated turn breaks that link. Use straight apostrophes. Typographic punctuation is refused. No confidence threshold has been set.

Historical refusals can contain any registered help text. Replay checks that it was allowed, without rerunning the original classifier. The refusal cannot grant authority. In the [R2 help review](../../r2/ai/README.md), four abstentions and a wrong topic remain unresolved. Independent authors, representative scenes, provider-change fault trials and approved decision thresholds are required before G3.

Run both original scorers with the R3 checkout.

```sh
set -o pipefail
python -B -m harness.stage1.ai.eval.run | cmp - harness/stage1/r3/ai/original.json
python -B -m harness.stage1.r2.ai.run | cmp - harness/stage1/r3/ai/service.json
python -B -m unittest -v prototype.tests.test_handoff.Policy harness.stage1.r2.ai.test_service
```
