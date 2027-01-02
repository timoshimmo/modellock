# Prompt 12 · Scene conversation and approval

[Run the local prototype](README.md) and explicitly select Interior. Ask “What colour is Accent?” or “Which camera is locked?”. Ask “Paint Accent”, then “clay”. Inspect the target and before/after colours. Revise to “Make Accent sage”, reject, or approve once. Render and revert to the imported appearance. Chat cannot approve, render or change the camera.

[Phone approval](../../harness/stage1/ai/evidence/phone.png) · [Laptop review](../../harness/stage1/ai/evidence/approval.png) · [Rendered still](../../harness/stage1/ai/evidence/still.png) · [Restored state](../../harness/stage1/ai/evidence/rollback.png)

## R6 intent and guidance

The local English grammar classifies the message before looking for a target and colour. It preserves the original wording for consent. Predictions such as “Will we see Accent in blue in the next render?” ask for clarification without retaining a choice. Only an immediate, recognised short reply can complete a missing choice. Asking about another object interrupts that exchange. The approval policy checks the wording again before accepting a plan.

Try “Make that blue”, then use the draft button to name Accent. Check the request and press Send. Choosing Revise after a two-part request restores the target and colour together. Changing the inspector selection does not retarget the request. Review the before and after values and explicitly approve or reject.

The [paired evaluation](../../harness/stage1/r6/README.md) found missed edits and an approval question mistaken for a prediction. Advice like “Would you choose sage for Accent?” can still produce a proposal. Reject any unintended plan. Descriptions of nearby objects can return the wrong object's colour. Check the hierarchy and use the import audit for source losses. Old conversations require the matching build.

## Authority and catalogue

The [single-owner architecture](../architecture/adr/ADR-015.md) remains in force. Only the active loopback session can read or change its current project. The server identifies this actor as local-owner across restarts. It rejects extra mutation fields. The caller cannot supply an actor, approval timestamp, candidate plan, history, tool name or scene payload. Project and version must match the current SQLite transaction.

| Input or state | Server decision | Evidence |
|---|---|---|
| Exact scene question after selecting Interior | Answer from the imported surface inventory and pinned room facts. Unknown IDs have no inferred match. | [Dialogue](../../prototype/dialogue.py) |
| Ambiguous target or colour | Clarify. Carry one explicit slot for one subsequent reply. No fuzzy object selection. | [Dialogue tests](../../prototype/tests/test_dialogue.py) |
| Single Accent tint | Build a pending visual-plan/2 under strict/1. Only appearance.tint/1 on Accent.color, from its imported value to sage #668676, clay #ba684c or blue #436486. | [Typed contract and validator](../../prototype/approval.py) |
| Placement, mesh, visibility, camera, unrestricted materials, approval through chat, arbitrary tools, external references or mixed instructions | No execution path. Refuse unsupported commands. Reject malformed requests before planning. | [Labelled challenges](../../harness/stage1/ai/eval/cases.jsonl) |
| Rejection, new turn during review, reset, expiry or scope mismatch | No grant. A new proposal has a new ID. Cancelling an unsent edit leaves the unchanged original pending. | [Authority tests](../../prototype/tests/test_authority.py) |
| Exact approval | Validate again at the locked project version. Commit the override and matched result together. A render remains a separate action. | [Event store and executor](../../prototype/project.py) |

The local English grammar answers questions and fills target and colour slots. It receives a detached projection of project, source, baseline, manifest, camera, version, ID-to-colour map and at most one clarification. Files, paths, arbitrary metadata and URLs never become instructions. After a refusal, priority rules route authority, camera, placement and appearance questions. The fallback is a small [offline help classifier](../../prototype/guidance.py) used after refusal. There is no external LLM, general language understanding, generated code execution or remote data transfer. A provider failure stops the new turn. Replaying a saved conversation does not call the planner.

## Approval and audit contract

- POST /propose accepts project, version and prompt (1–256 printable characters). History records the prompt locally in plaintext. Use synthetic text only. Each accepted turn increments the project version, including answers, refusals and clarifications. New projects start with no transcript.
- The plan ID is SHA-256 over the complete sorted compact JSON body excluding id. It binds actor, project, source, baseline, protected manifest, selected camera, pre-turn version, instruction and prior-slot digest, versions, issued time, expiry, permission, status, target, property, values, impact, evidence, assumptions, dependencies, warnings and rollback reference. The server reconstructs this body and checks target and colour against the request independently of planner output. The hash identifies content. It is not a bearer credential.
- POST /approve and /reject accept project, current pending version and plan ID. The proposal occupies the next version after its input. Approval is valid from issue until just before issue + 300 seconds. Five minutes is a provisional local choice. The host clock and OS owner are trusted. Reject can retire an expired proposal. Server time governs even if the client clock differs. In R1 the local store remembers expiry observed on a pending-state read or approval attempt across clock reversals and restarts. An unobserved interval still depends on host time.
- A successful approval consumes the plan in the same BEGIN IMMEDIATE transaction. The tuple of owner, project, pending version and plan ID serves as the retry key. A duplicate while still applied returns the existing result. After a subsequent transition, stale retries are denied. There is no lasting grant. Expiry affects pending approval only.
- POST /rollback appends a derived version restoring the imported scene and withdrawing the current preview. Apply and revert independently compare the full protected inventory, camera and expected surface colours before returning the checked result. Rollback does not generate a second still. Render verification separately checks the evaluated worker capture and image hash.
- The [event example](../../harness/stage1/ai/evidence/history.json) records ordered actions. The store links entries by previous digest. A turn records actor, timestamp, grounding, prompt, reply, provider/model/prompt/schema versions, optional plan and replaced plan ID. Decisions record plan ID, owner, project, baseline, permission, time and version. Apply and rollback also record the three checks, result version and digest. The [render report](../../harness/stage1/ai/evidence/report.json) links the plan, decision, evaluated capture, worker identities and PNG. Failed transactions leave no partial event. This lab has no independent security log or multi-user retention policy.

## Evidence and remaining decisions

[Evaluation and confidence limits](../../harness/stage1/ai/eval/README.md) cover 80 labelled turns, all 79 canonical IDs, 192 invalid plans and 16 refusal-help cases. Exact matching is a categorical eligibility condition. No universal probability threshold was inferred. The small synthetic corpus cannot establish production accuracy. Require independent held-out scenes, reviewed confidence policies, provider terms, identity, retention and isolation before expanding scope.

[Prompt 12](../../prompts/12-stage-1-ai-plan-and-approval-workflow.md) maps AI-FR-001, AI-FR-002, AI-FR-003 and AI-FR-007 to the transcript, grammar and browser flow. AI-FR-004, AI-FR-005, AI-FR-006, AI-FR-010 and AI-FR-013 map to the typed policy, decisions and authority tests. AI-FR-008, AI-FR-009, AI-FR-011 and AI-FR-012 map to the recorded versions, restricted provider interface, labelled evaluation and injection cases. These are prototype observations only. Cross-device accounts, provider substitution in production and approved calibration are untested. The nine R13 holds and human test-control acceptance remain open.
