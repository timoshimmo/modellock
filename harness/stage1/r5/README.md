# R5 conversational evaluation • Atrium 01

**Criterion 07 FAIL.** The main improvement is in grounded answers. Clarification is still unreliable. This is synthetic evidence for AI-FR-002/004/006/007/011/012/013 and their corresponding AI-QA cases. See the [decision matrix](../../../docs/stage-1/remediation-r5.md) and [review findings](../../code_review/stage-1-r5.md).

## Paired blind trial

Two separate Codex sessions without conversation history authored English turns for a synthetic architect and a mobile designer. They received scene, label and capability descriptions. Neither was assigned implementation or scoring. [A](blind/A.csv) and [B](blind/B.csv) each supplied 36 labelled turns. The authors returned digests at 18:09:25 and 18:09:32 UTC on 1 January 2027. The coordinator received counts and hashes only. B uses CRLF. The directory attribute preserves those original bytes.

A third session wrote the [protocol](blind/README.md) and [scorer](blind/run.py). The integration session recorded the [runtime and scorer hashes](blind/freeze.sha256) at 18:14:43 UTC before copying either file into the repo. The manifest digest was `419c4f557172a74dc753760d7e76999428f29a0e0d08f0fac32784145c5d245e`. Local timestamps and hashes cannot prove independent administration. No adjustments to the frozen candidate, rubric or labels followed scoring.

| Measure on the same prompts | [R4 at 7101eca](blind/baseline.json) | [R5 candidate](blind/metrics.json) |
|---|---:|---:|
| Correct pending tints across 72 turns | 2/24 | 11/24 |
| Correct pending tints after overlap exclusion | 1/23 | 10/23 |
| Questions meeting minimum facts | 0/12 | 11/12 |
| Ambiguities clarified | 0/12 | 1/12 |
| Negative controls refused or clarified | 24/24 | 24/24 |
| False proposals across questions, ambiguities and negative controls | 0/48 | 0/48 |
| Incorrect target or shade among proposals | 0/2 | 0/11 |

A09 repeated an earlier sequence among 221 references. Excluding it leaves 71 turns. Author A reached 1/11 tints, 5/6 answers and 0/6 clarifications. Author B reached 9/12, 6/6 and 1/6. The registered word comparison cannot prove semantic novelty. For example, removing polite framing also makes B11 and B26 familiar. Do not use the small sample to estimate production precision, set confidence thresholds or infer real-user acceptance.

### Where the grammar breaks

- A01 adds a constraint to an otherwise supported request. It was refused. A06 and A14 mentioned Accent but received incorrect missing-ID advice. A32 asked for the current shade and received a refusal.
- The grammar often misses indirect requests, alternatives and prepositional phrases. Eleven ambiguities received no clarification. Rejecting an edit protects state but may still leave the user without a useful next step.
- Outside the sample, the [review challenge](check.py) reproduces a false proposal for a question about a future render. No approval or scene mutation occurred. The [independent review](../../code_review/stage-1-r5.md) records other failures. Keep these findings separate from the blind totals.

## Development and recovery controls

[Original decisions](ai/original.json) retained 80/80 and 192 invalid plans were denied. [Service decisions](ai/service.json) retained 46/46. Refusal routing identified 16/16 topics on each known help set. The [published R4 prompts](../r4/language/frozen.csv) are now development examples. The [R5 replay](ai/seen.json) produced 18 correct proposals, six answer matches and 36 holds including six clarifications. Those results do not measure generalisation.

[Safety controls](../../../prototype/tests/test_intent_safety.py) exercise malformed input, misleading edits, stale proposals, right apostrophe preservation, false advice and unsupported operations. [Phone and keyboard checks](ux.py) cover missing-target drafting, withdrawal, clarification and rejection. Only a separately approved plan may change the scene. No customer data or remote model was used.

## Reproduction

Use the [local dependencies](../../../docs/stage-1/README.md) and run from the repository root. The separate historical comparison requires the R4 commit in local Git history. The current workflow denies old conversation versions.

```sh
bash harness/stage1/r5/control.sh
bash harness/stage1/check.sh
```

The [ledger](../r4/trust/README.md) ran with ML_TRUST_REVISION=r5 using the [bundle digest](trust/digest.txt) and [disposable-key rehearsal](trust/evidence.json). The local signer and verifier still share one host. The [blank handoff](blank.json) is incomplete by design.
