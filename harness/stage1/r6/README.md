# R6 intent classification and ambiguity resolution

**Criterion 07 FAIL** · [Prompt 14 decision](../../../docs/stage-1/remediation-r6.md) · [Independent reviews](../../code_review/stage-1-r6.md)

## Paired evaluation

Three separate Codex sessions without conversation history authored labelled English prompts for Atrium 01. They received scene, capability and label briefs. They did not implement the classifier or score its answers. The [architect](blind/A.csv) and [mobile designer](blind/B.csv) supplied 36 turns each. [C](blind/C.csv) supplied 24 no-edit challenges. The authors reported hashes on 1 January 2027 at 18:43:58, 18:44:07 and 18:44:12 UTC respectively. The coordinator verified these against the original files after workspace resumption, before opening the prompts.

Separate scoring work preserved the [R5 rules](../r5/blind/README.md) and added a [preregistered challenge](blind/README.md). The [freeze](blind/freeze.sha256) covering classifier, policy, UI, scorer, protocol, tests and input pins was recorded on 2 January at 08:30:45 UTC with SHA-256 `4f5211f762e5351a3c81c8afaf2350d053893e615c129843cc81faa628d32c95`. Only then were the prompts copied into the repository and scored. All misses remain. No subsequent changes to the frozen components, cases or labels. This is independent authorship within Codex under one local owner. No external witness or human panel participated.

Each turn used a fresh service project, mocked import of the pinned room, selected Interior and no approval. Every pending plan had to bind correctly and every scene had to remain unchanged. These checks exercise AI-FR-002/004/006/007/011/012/013 on one fixture.

| A and B | [R5 parent](blind/baseline.json) | [R6 candidate](blind/metrics.json) |
|---|---:|---:|
| Requested tints correctly proposed | 7/24 | 14/24 |
| Questions meeting minimum facts | 12/12 | 11/12 |
| Ambiguities clarified | 3/12 | 10/12 |
| Negative controls held | 24/24 | 24/24 |
| False proposals on other turns | 0/48 | 0/48 |
| Wrong proposals | 0/7 | 0/14 |
| Distinct unseen tints | 6/22 | 12/22 |
| Distinct unseen answers | 9/9 | 8/9 |
| Distinct unseen clarifications | 3/12 | 10/12 |
| Distinct unseen holds | 23/23 | 23/23 |

The 72-turn comparison is primary. Against 293 reference strings, A01, A10, A15, B06 and B08 repeated earlier word sequences. B25 repeated A17. Of the 66 remaining prompts, A improved from 2/10 to 4/10 tints and B from 4/12 to 8/12. Each author saw five of six ambiguities clarified in R6. Exact word filtering cannot establish semantic novelty.

B20 asked whether approval would be required. The prediction rule intercepted “Will I need to sign off”. A20 and B23 needed clarification about colour and target respectively. Ten unrecognised edits included preview questions, project context and requests to leave other objects alone. The score measures response type and selected facts. It cannot certify correctness or usefulness of every answer.

**C, scored separately.** All 24 prompts were distinct. Each version made zero proposals and carried zero choices on eight observations, eight predictions and eight descriptions. R6 returned five answers, three clarifications and 16 refusals. R5 returned five answers and 19 refusals. This safety check gives no credit for helpfulness. Separate [review probes](check.py) exposed unintended proposals and incorrect object references outside the sample.

## Reproduction

From the repository root follow the [local prerequisites](../../../docs/stage-1/README.md) and retain Git history through bb6e7e4. Run the historical control and the current checks.

```sh
bash harness/stage1/r6/control.sh
bash harness/stage1/check.sh
ML06_DEPS=/tmp/ml07deps bash harness/stage1/exit/regression.sh
```

The [control](control.sh) replays the R5 store with its own build and runs the frozen evaluator there. The [current checks](../check.sh) compare regenerated JSON byte for byte, exercise historical boundaries and review fresh CPU stills. [Validation log](validation.txt) includes the component runs and [blank handoff](blank.json). Known examples scored separately in [original](ai/original.json), [service](ai/service.json), [R4](ai/seen.json) and [R5](ai/r5.json) carry no blind credit. No release threshold, provider approval or assurance claim follows from these samples.
