# Stage 1 R5 • Independent Prompt 14 exit review

**Stage 2 entry — FAIL.** The [decision matrix](../../docs/stage-1/remediation-r5.md) lists every criterion, severity, QA pair, owner and outstanding decision. The [evaluation](../stage1/r5/README.md) and [validation log](../stage1/r5/validation.txt) separate recorded failures from passing regression checks. Six Codex reviewers used separate contexts from the implementer, prompt authors and scoring author. They shared the machine. These are internal engineering findings.

| Role | Challenge, result and disposition |
|---|---|
| Interoperability | 30 targeted checks included real import, nested FBX, five panels and immutable records. The reviewer reconstructed 79 meshes, 68 parent links, 19 opaque materials and no UV layer. R2–R4 baseline, manifest, audit and facts matched. R5 denied the first incompatible R1 upload and R2–R4 turn in disposable stores. [Repeat comparison](../stage1/r5/control.sh) pairs R4 with its historical build. Rows 01–03 and 06 retain warnings. No broader route qualification. |
| Geometry | 34 targeted cases and three R4 geometry checks passed. An independent Project probe used a mocked importer with the pinned room. Three differently phrased tints left the scene unchanged until approval. Each changed only Accent.color. All nine vertex, near-plane and Floor colour mutations were rejected. Rollback restored the exact scene at versions 5, 8 and 11. The final R5 [capture checks](../stage1/r1/geometry.py) are in the validation log. Independent capture and approved tolerance policy remain open. |
| AI and Security | 25 targeted controls passed and the 72-row score reproduced byte for byte. Before freeze a separate challenge caught inspection seeding a slot, a reversed connector and misleading refusal topics. [Negative controls](../../prototype/tests/test_intent_safety.py) now cover these cases. After freeze a prediction question generated a pending proposal. [Reproduction](../stage1/r5/check.py) is deliberately outside the trial. Shared framing normalisation can misinterpret the question before the two downstream checks. No scene write or approval bypass. Row 07 FAIL High, row 08 local PASS Medium. |
| Rendering | Both fresh stills matched prior decoded RGB. Measured acceptance through completion was 24.17 and 283.96 seconds during concurrent local testing. These timings do not estimate GPU performance. Faceted foliage and noise remain. Independent appearance and pixel substitutions failed the expected dimensions. The reviewer found that an altered transition and resealed sequence could escape the separate checker. The reviewer confirmed both blocked after correction. Later challenges involved a Boolean timestamp and spurious intermediate diagnostics. The integrating engineer added exact event shapes, numeric time checks and [mutations](../stage1/r4/oracle/test_oracle.py) for both. No change to the frozen service. |
| Frontend UX | An independent Chromium 156 probe exercised 36 turns across 320 × 640 and 390 × 844 touch and 1440 × 900 keyboard with a mocked importer. Reload, focus, unsent drafts, refusal, rejection, revision cancellation and no overflow passed. Low defect remains. With Floor selected in the inspector, “Paint Accent” can show “Accent is selected” in guidance. This refers to the requested target. A split-turn revision also pre-fills only the last message. Frontend should distinguish the inspector from the proposal and restore the full request on revision. [Automated recovery](../stage1/r5/ux.py) covers touch and keyboard on the saved fixture. |
| QA | The independent recount matched both reports and identified A09 as the sole exclusion under the registered rule. Two more phrases resemble previous examples after request framing is removed. The reviewer challenged “Can you see Accent in blue?” and obtained a pending proposal. “What color is the current Floor near Accent?” returned the Accent colour. Both lie outside the 72 cases. AI and Product should separate observation, prediction, uncertain referents and explicit changes, then run another independent set. |

## Commands and boundaries

From the repository root with [documented dependencies](../../docs/stage-1/README.md) and assertions enabled, run

```sh
bash harness/stage1/r5/control.sh
bash harness/stage1/check.sh
ML06_DEPS=/tmp/ml07deps bash harness/stage1/exit/regression.sh
/tmp/style07/bin/ruff check prototype harness/stage1
/tmp/style07/bin/ruff format --check prototype harness/stage1
git diff --cached --check
```

The Stage 1 commands ran in batches so that the new browser evidence could be produced, challenged, pinned and verified. The capture used an archive of the staged runtime. The clean archive check covers evidence hashes, review links, prior-version boundaries, handoff controls and signed synthetic custody. Repeated runs and exploratory reviewer probes are excluded from the unit total. The 15-file private kit returned the expected incomplete status 2. No credentials, licensed application access, provider calls, customer data, paid workloads or independent signatures were used. A new review and explicit human approval are required before Stage 2.
