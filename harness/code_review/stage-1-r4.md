# Prompt 14 independent review • Stage 1 R4

**Stage 2 entry — FAIL.** The [matrix](../../docs/stage-1/remediation-r4.md) records the individual decisions, owners, requirement IDs and pending approvers. Read [results](../stage1/r4/validation.txt) alongside the [blind decisions](../stage1/r4/language/metrics.json). A passing regression that reproduces a known failure provides evidence of that failure.

Six separate Codex reviewers challenged the work. They did not author the new evidence tools. This is internal technical review on one host. Reviewers used the R3 control or preliminary R4 captures while the final build was being exercised. The integrating engineer repeated the automated checks against the final build. No reviewer granted external access or approval.

| Review | Evidence challenged, finding and disposition |
|---|---|
| Interoperability | Twenty focused store, importer, worker and nested-scene tests passed. A fresh import matched the archived scene, manifest and audit. The reviewer rebound a duplicate schema or object list through the store writer and recovered READY. This Medium restore gap is closed for application reads by strict decoding, exact bytes, baseline keys and scene identity. [Store regressions](../../prototype/tests/test_dispatch.py) include both substitutions and replacement on three frozen tables. A test initially nested transactions. Setup now resets before creating the test blobs. The final reset hides old projects, so [replay](../stage1/replay.py) examines each prefix. Licensed route coverage remains High risk. |
| Geometry | The R3 pair matched independent arithmetic. Resealed vertex and pose edits failed their own dimensions. The reviewer then removed rollback checks, changed camera verdicts and substituted a Boolean attempt. The first checker missed these contradictions. The [archive suite](../stage1/r4/oracle/test_oracle.py) now enforces typed consent, attempts, terminal diagnostics and report flags. Medium finding closed in the checker. Independent observation and tolerances remain open. |
| AI and Security | The [unseen evaluation](../stage1/r4/language/README.md) reproduced byte for byte. Removing only the comma from R4L007 recovered a proposal. Six ambiguous cases elicited no clarification. The reviewer checked 18 language and authority tests plus the replacement test. Row 07 fails at High severity. The explicit single-owner approval flow still passes locally. No grammar or label tuning followed the trial. |
| Rendering | The reviewer checked both preliminary pairs and decoded the second against independent RGB pins. Vertex, camera and colour perturbations failed separately. A resealed contradictory image reason, missing diagnostics or zero completion passed the first archive checker. Live report comparison denied these edits. The [second calculation](../stage1/r4/oracle/audit.py) now checks image statistics and usage. All six repeat substitutions failed and both clean inputs matched. Faceted foliage and noise remain visible. No quality or GPU decision follows from repeatability. |
| Frontend UX | Chromium 156 with R3 seed at 390 × 844 touch and 1440 × 960 keyboard withheld corrupt returns. A valid Detail report or PNG substituted for Preview was withheld. Drafting preserved server state, revisions withdrew stale consent and proposals required review. Medium guidance defect remains. R4L004 elicited camera advice and R4L007 suggested sage despite asking for blue. [Guided recovery](../stage1/r4/ux.py) exposes the available questions and colours after refusal and never sends automatically. Real device and assistive technology review remains open. |
| QA | The reviewer held a second SQLite writer during pool rejection and reproduced a stranded job. The [dispatcher](../../prototype/server.py) now retains the rejected ticket even under contention. The independent repeat reached retryable failure with no output or usage after release. Eight ledger tests and the frozen R3 control reproduced. A locked ledger withheld verification. After lock release, one match and one replay denial followed. Medium operational exposure remains for independent recovery and metering. |

## Reproduction

Use the [Stage 1 dependencies](../../docs/stage-1/README.md) on the pinned Linux CPU environment, with Python assertions enabled. The ledger uses temporary SQLite 3.37+ and disposable Ed25519 keys. Run from the repository root.

```sh
bash harness/stage1/check.sh
ML06_DEPS=/tmp/ml07deps bash harness/stage1/exit/regression.sh
/tmp/style07/bin/ruff check prototype harness/stage1
/tmp/style07/bin/ruff format --check prototype harness/stage1
git diff --cached --check
```

The commands in the Stage 1 script ran in batches to generate, compare and then seal the evidence. The final capture used an archived build with the same runtime files. Preliminary iterations and reviewer probes are excluded from the test count. R3 historical pins apply at c65561c. The R4 archive pin is a local first observation. The [handoff checker](../stage1/r2/external/README.md) returned exit 2 as expected for an empty programme. Retain the local-only scope and keep external inputs, delivery and Stage 2 closed.
