# Independent Stage 1 R6 review · 2 January 2027 UTC

**Stage 2 entry FAIL.** Six separate Codex reviewers challenged the frozen candidate directly. They made no changes. These local checks do not supply independent administrative control, licensed operators or human approval. The [13-row decision](../../docs/stage-1/remediation-r6.md) assigns test IDs, owners and actions. [Component log](../stage1/r6/validation.txt) counts the integrated suites once, excluding overlapping reviewer runs.

## Findings and disposition

- **Interoperability · 01, 02, 03, 06 warnings.** Real pinned import matched the R5 facts, audit, manifest and baseline. The 79 meshes and 19 materials have no UV or texture evidence. Nested-01 still loses the active camera. A direct service question about what changed on import returned the tint scope. “Show import audit” disclosed the loss. Door 99 silently disappeared from a query about two doors. BIM to retain the audit as authority while AI resolves missing IDs.
- **Geometry · 04, 05, 09 pass locally, 11 High warning.** An independent directed-edge reconstruction cancelled interior triangle edges and matched 1,190 polygon boundaries across 2,948 triangles on 79 meshes. Before the new renders completed, 12 current-verifier controls on R5 captures covered single-step vertex, field-of-view and colour changes plus missing and duplicate objects. The integrated geometry run then checked R6. Route tolerances, original matrices, physical lens and multi-slot assurance remain open.
- **AI and Security · 07 High failure, 08 local pass.** “Would you choose sage for Accent?” produced a pending sage plan. “Can we see sage before signing off?” retained a colour and a subsequent “Accent” proposed it. Removing the sign-off phrase prevented that plan. A question about Door 99 near Accent returned Accent's colour. No approval or scene change occurred. Preserve the server approval boundary and require clarification of advice and unresolved subjects in the next revision.
- **Rendering · 10 local pass, 11 High and 12–13 Medium warnings.** Both local frames matched R5 decoded RGB. Rendering to verification took 12.17 and 96.06 seconds on CPU. The verifier rejected old job identities. In memory, changing the old capture's job field to the new identity let both earlier capture and PNG pairs pass the low-level checks. This demonstrates that those checks alone cannot establish freshness. There is no evidence of replay in the actual run. Require independent capture provenance and measured GPU quality and cost.
- **Frontend · 08 and 13 Medium UX risk.** At 320 × 640, inspecting Door 1 and asking to paint the door blue required a draft, manual submission and an explicit Accent plan. After another tab rejected the proposal, the first tab received STALE_PROJECT and left Approve enabled. The server preserved the rejection. Refresh removed the stale controls. Disable them until resynchronisation. Criterion 08 measures server authority. Physical device and accessibility acceptance remain open.
- **QA · 07 High failure, 13 Medium warning.** QA verified parent module hashes, counts and paired identities and reproduced the [candidate results](../stage1/r6/blind/metrics.json) byte for byte. The 293 prior entries contain 276 unique word sequences. B20 regressed. Questions about the current door near Accent and a sofa next to Floor returned the nearby named object. Dispatch, duplicate submit and retry controls passed locally. Provider failure and independent metering remain untested.

## Checks

Reviewers used these commands or their listed individual cases from the repository root. In-memory challenges used the R2 service fixture, the current Project API, FBX source records and the R4 oracle. The rendering review used the fresh run before archival. The UX reviewer used a second Chromium tab with the seeded store. The lead ran the integrated [browser checks](../stage1/r6/ux.py) separately.

```sh
sha256sum --quiet -c harness/stage1/r6/blind/freeze.sha256
python -B -m unittest -v prototype.tests.test_handoff.WorkerOutput prototype.tests.test_readiness.Upload prototype.tests.test_project.Workflow.test_reject_unknown_before_parser harness.stage1.r3.bim.test_nested
python -B -m harness.stage1.r1.geometry harness/stage1/r5/run Geometry.test_snapshot Geometry.test_manifest
python -B -m unittest prototype.tests.test_project.Workflow.test_immutable_records prototype.tests.test_project.Workflow.test_explicit_approval_and_rollback prototype.tests.test_intent_boundaries.IntentBoundaries.test_explicit_request_approval_and_exact_rollback prototype.tests.test_project.Workflow.test_missing_inconclusive_and_spliced_results
python -B -m unittest prototype.tests.test_authority prototype.tests.test_intent_boundaries prototype.tests.test_intent_safety prototype.tests.test_dialogue harness.stage1.r6.blind.test_blind harness.stage1.r5.blind.test_blind
python -B -m harness.stage1.r6.blind.run | cmp - harness/stage1/r6/blind/metrics.json
python -B -m unittest -q harness.stage1.r6.blind.test_blind harness.stage1.r5.blind.test_blind prototype.tests.test_intent_boundaries prototype.tests.test_dispatch
python -B -m unittest -q prototype.tests.test_pipeline.Pipeline.test_interruption_recovery_and_bounded_retry prototype.tests.test_pipeline.Pipeline.test_stale_attempt_cannot_cancel_or_replace_queued_job prototype.tests.test_pipeline.Pipeline.test_duplicate_submits_race_across_two_connections
python -B -m harness.stage1.r4.oracle harness/stage1/r5/run
python -B -m harness.stage1.r4.oracle harness/stage1/r6/run
ML_CUSTODY_RUN=harness/stage1/r6/run python -B -m unittest harness.stage1.r4.oracle.test_oracle -q
python -B -m harness.stage1.replay harness/stage1/r6/run
```

Before freeze, the existing refusal test exposed a two-target edit classified as a choice in all three contexts. Restricting the fallback fixed the error. All 41 pretests passed before the blind run. No tuning followed disclosure. Preserve the failed examples for regression testing and obtain a fresh independent evaluation for the next candidate.
