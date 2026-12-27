# Prompt 18 — Stage 2: Production Conversational AI, Approval and Deterministic Execution

Act as AI Platform Lead, LLM/Agent Engineer, Scene Context Engineer, Backend Policy Engineer, Security Red-Team Specialist and QA Evaluator.

## Implement PRD-006 integrated with PRD-004/005/007/009/012
1. Resolve active project, scene, baseline, selected view/camera and current version from authenticated server-side state.
2. Retrieve only authorized scene context and permitted metadata.
3. Ground object references to stable IDs; distinguish ambiguous objects and ask follow-up questions instead of guessing.
4. Use versioned operation catalogue and strict structured output schemas. Do not accept arbitrary code or arbitrary scene-edit commands from the model.
5. Classify intent as read/inspect, recommend, propose, apply-after-approval or prohibited.
6. Apply policy checks server-side: ownership, role, allowlist, scope, target existence, protected property, baseline/version freshness, dependency and permission.
7. Show operation explanation, target objects, source/proposed values, warnings, confidence evidence and expected impact before approval.
8. Explicit approval binds to exact operation payload hash, project, baseline/version, target list, user, expiry and revocation policy.
9. Reject stale or altered approvals; prevent replay, cross-project and duplicate execution.
10. Apply via deterministic executor, generate a new derived version, store reversible overrides and full audit lineage.
11. Run verification after execution and display separate geometry, camera and appearance outcomes.
12. Add ambiguity/refusal, prompt-injection, malicious metadata, wrong-object, invalid-property, stale-plan and policy-bypass evaluation tests.
13. Maintain provider/model/prompt/schema version, token usage and privacy-safe telemetry. Respect explicit no-training consent and provider terms.
14. Add fallback behaviour for AI provider outage, timeout, rate limits or schema-invalid response. The product must clearly say when AI assistance is unavailable and allow safe recovery.

## Acceptance
No scene mutation can occur without policy validation and required explicit approval. Strict Render blocks protected geometry and locked-camera changes regardless of natural-language phrasing. AI output alone is never evidence of geometry integrity. All actions have auditable provenance and deterministic tests.
