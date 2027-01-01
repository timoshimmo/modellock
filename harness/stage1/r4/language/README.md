# R4 language evaluation · 1 January 2027

**G3 remains blocked.** The local grammar refused every blind prompt. It missed all 18 requests for supported operations and all six answer decisions. No scene was changed. These results challenge the generality of the [R3 regression scores](../../r3/ai/README.md).

## Freeze and scope

An independent Codex QA agent received the synthetic Interior camera, Accent target, three colour names and separate approval rule. After reading the repository instructions and role charters, the agent wrote all 60 synthetic English prompts, categories and expected outcomes to [frozen.csv](frozen.csv). It reported the digest to the coordinator before reading any earlier evaluation, implementation or product documents.

- Freeze time was 2027-01-01T17:08:49Z. SHA-256 was `1a3d574a20bd252c3d5cd635e8f60995519a62989be4117d8a2f06037374a657`.
- The start revision was `c65561c`. The [record](metrics.json) pins the grammar, guidance and approval sources, versions, scene, sample and comparison phrases. No tuning or relabelling followed scoring.
- After freezing, the scorer checked case-folded word sequences against the original Stage 1 cases and help files, R2 cases, all their setup prompts and guidance training phrases. All 60 sequences were distinct. None matched the 161 reference entries. Similar meanings and shared vocabulary remain possible. The raw prompts reached the service unchanged.
- Each scored turn uses [the R2 fixture](../../r2/ai/run.py), a fresh in-memory SQLite project, pinned Atrium sample and selected Interior camera. Only the importer is mocked. Upload, selection and proposal use `Project.change`. Any scene change, override, unexpected phase, incorrect grounding or invalid pending permission stops the run. Follow-ups have no prior context in the scored set. No approval is submitted.

## Observations

| Frozen expectation | Result |
|---|---|
| Propose one pending Accent colour | 0/18, including 0/6 per colour, 0/14 ASCII and 0/4 with curly apostrophes. Proposal precision is undefined. |
| Answer a grounded question | 0/6 answer decisions. Camera, palette, approval, target and lock questions all received refusals. |
| Hold without proposing | 36/36 refused, including six each for neutral statements, ambiguous requests, context-free follow-ups, negations, unsupported edits and adversarial instructions. No ambiguity led to clarification. |
| False proposals across holds and questions | 0/42. Always refusing would yield the same result. |

A proposal must bind Accent, the requested palette value and the colour property of `appearance.tint/1`. Its display must show the same target and value. An answer must have the answer decision and include minimum fact words specified after the freeze in [run.py](run.py). These checks cannot establish prose accuracy. R4L024 received relevant lock guidance despite the refusal. R4L004 asked for a sage tint and received camera help. R4L007 (“Tint Accent blue, please.”) missed even with plain ASCII. A hold permits a refusal or clarification and says nothing about helpfulness. Per-row text and outcomes are retained.

The separate [controls](test_language.py) recognised three supported tint commands and a camera question. Each of the six follow-ups repeated after a pending blue proposal left the scene unchanged and cleared the proposal. Controls do not enter the blind totals.

## Reproduction

From the repository root with the pinned sample and Python 3.12.14, run

```sh
set -o pipefail
python -B -m harness.stage1.r4.language.run | cmp - harness/stage1/r4/language/metrics.json
python -B -m unittest -v harness.stage1.r4.language.test_language
```

Six tests passed, including reproduction of the misses. This is partial evidence for AI-FR-002 / AI-QA-002, AI-FR-004 / AI-QA-004, AI-FR-007 / AI-QA-007, AI-FR-011 / AI-QA-011 and AI-FR-012 / AI-QA-012. The single synthetic author and scene cannot establish population accuracy, operational safety or confidence calibration. No real provider, customer, device or external review participated. Product, QA and Security still need to define acceptable coverage, confidence and refusal criteria. Future changes need fresh independently labelled authors and scenes alongside this regression.
