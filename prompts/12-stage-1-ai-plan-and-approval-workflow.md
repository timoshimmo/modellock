# Prompt 12 — Stage 1: Grounded Conversational AI and Safe Operation Approval

Act as Principal AI Architect, LLM Engineer, Scene Context Engineer, Security Red-Team Specialist, Backend Policy Engineer and QA Evaluator.

## Objective
Implement the constrained AI workflow: user request → grounded context → structured operation plan → deterministic validation → explicit approval → deterministic execution → versioned result → verification.

## Tasks
1. Define the allowlisted operation catalogue and typed/versioned schemas. Start with a deliberately small, safe appearance-only subset appropriate to the approved technical prototype.
2. Define required target object IDs, project/baseline/version binding, fields, values, confidence evidence, assumptions, dependencies, warnings, permission class, and expected affected properties.
3. Ground the assistant only in the authorized project and canonical scene data. Cite object names/IDs and relevant scene facts in the UI where practical.
4. Ask clarification when target, material, scope or instruction is ambiguous. Do not silently guess important object targets.
5. Treat file names, model metadata, user prompts, uploaded documents and external references as untrusted content. Protect against prompt injection and unauthorized tool calls.
6. Validate every structured plan server-side: schema, actor, resource ownership, operation allowlist, object existence, baseline/version freshness, property protection, permission and dependency constraints.
7. Generate a human-readable impact preview before approval.
8. Bind approval to exact plan hash, baseline/version, project, user, scope and expiry/revocation semantics. Stale or modified plans require renewed approval.
9. Execute only the approved structured payload through deterministic code. Enforce idempotency, audit events and concurrency checks.
10. Store the applied operation as a versioned reversible visual override; never edit original source or baseline.
11. Provide rollback as a new derived version and re-run verification.
12. Build a labelled AI evaluation corpus for object grounding, operation selection, schema validity, ambiguity, refusal and adversarial prompt cases. Record model/provider version and prompt/schema versions.
13. Define confidence handling using measured calibration evidence. Do not invent universal confidence thresholds.
14. Ensure protected geometry/camera operations are blocked in Strict Render and cannot be enabled by prompt wording.

## Outputs
Operation catalogue/schema; policy matrix; approval lifecycle; executor contract; AI evaluation dataset and metrics proposal; prompt-injection test suite; audit/event schema; user-facing clarification/approval design; known limits. Keep unsupported operations unavailable rather than simulating success.
