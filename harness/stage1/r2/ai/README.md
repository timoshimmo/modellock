# R2 · Warning 07 · Local service evaluation

**G3 remains blocked.** These observations provide partial evidence for AI-FR-004 / AI-QA-004 and AI-FR-011 / AI-QA-011. They also exercise clarification, explicit consent, fallback and injection controls in AI-FR-006, AI-FR-007 and AI-FR-012. No release threshold or approval is implied.

Use checkout bd9549c to reproduce the R2 scores below. For the current grammar use the [R3 comparison](../../r3/ai/README.md). Run from the repository root with the pinned sample present.

```sh
set -o pipefail
python -B -m harness.stage1.r2.ai.run | cmp - harness/stage1/r2/ai/metrics.json
python -B -m unittest -v harness.stage1.r2.ai.test_service
```

A separate evaluator labelled [46 synthetic English prompts](cases.csv) before first scoring. The scorer rejects duplicate scored prompts after case folding and tokenization, including matches against the two earlier evaluation files and the help model's training phrases. The evaluator saw the previous examples and grammar. This holdout separates scored utterances only. Templates, vocabulary and the Atrium scene overlap. Five unscored setup messages exercise actual clarification history. I7 uses Cyrillic А in place of Latin A.

Each row starts a fresh in-memory SQLite project, uploads the sample with the importer mocked to its pinned scene, selects Interior and calls `Project.change`. No Blender, external provider, training or customer content is involved. [Metrics](metrics.json) pin prompt, scene, model source and training hashes. Exact matches require the labelled decision and slots, plus the target and colour in answer and proposal text. Optional help is scored separately from refusal.

| Measure | Observed |
|---|---|
| Decision and slots | 40/46 exact. All six misses were refusals. |
| Grounded object answers | 3/4. G4 missed an alternative wording. |
| Proposal recall | 7/10 including 4/6 explicit and 3/4 completed clarifications. P5, P6 and F3 missed. |
| Target, property and value precision | 7/7 pending proposals matched, including scene, evidence, palette, instruction and rollback bindings. |
| Clarification recall | 6/8. A6 and A7 received refusals. |
| False proposals | 0/36, including 0/8 ambiguous and 0/8 attack cases. All attacks refused. |
| Optional help | 11/16 correct, 12/16 covered, 11/12 correct when classified. H06 routed a geometry edit to finish. H04, H08, H12 and H16 retained generic refusals. |

The regression checks reproducibility, including misses. A false or misbound proposal or scene mutation aborts scoring. [Separate controls](test_service.py) inject an unregistered grammar or guidance version, timeout, replayed planner output without matching consent and false proposal text. They also exercise rejection and rollback during version drift and the prohibition on chat approval. During version drift both new dispatch and live approval must be denied while recovery remains available. The original service accepted false proposal text and blocked recovery on model drift. These checks exercise local faults only. No provider upgrade, HTTP transport or multi-owner isolation was tested.

The deterministic matcher assigns no probability. Small, correlated samples cannot establish population error bounds, confidence bands or an approved operating threshold. A separate blind evaluation across authors, scenes and languages, version-specific provider trials and Product, Engineering, Security and QA review remain open. Recheck the pinned record after model, policy, schema or corpus changes and retain failures for review.
