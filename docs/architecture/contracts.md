# Proposed shared contracts

[ADR-012](adr/ADR-012.md) proposes versioned schemas shared across the API, scene tools and workers. This catalogue defines the minimum joins to test. It does not settle OD-001 or replace approved wire schemas, field dictionaries, provider contracts or tolerance profiles. See Master A5, A6 and A13.5 and the [operation inventory](../requirements/api-service-inventory.csv).

## Authority and representation

Use one registry of schema versions and compatibility fixtures. A Python domain validator, TypeScript client and each native adapter must agree on valid and invalid examples. The server derives project authority from the session and checks every reference against its parent. An ID or digest carries no permission. Reference types are distinct even when represented by strings.

| Proposed type | Meaning and rejection rule |
|---|---|
| Id of resource kind | Opaque, nonempty, project-scoped identifier. Reject wrong type, project or parent. Never coerce to a numeric identifier. |
| Revision | Opaque expected-version token. Compare atomically on writes. A token for an old head cannot authorise a new edit. |
| BlobRef | Object generation, content digest with algorithm and encoding, byte count and media type. Fetch by scoped capability. Reject mutable references, unapproved schemes and byte mismatches. |
| Measured quantity | Finite value, unit and precision profile. Use lossless text or pinned binary representation across runtimes. Preserve source basis and conversion metadata. Never round into tolerance. |
| EvidenceRef | Immutable evidence identifier, producer build, profile version and BlobRef. Unavailable evidence has an explicit reason and cannot serve as a passing record. |
| PolicyRef | Versioned rules and scope. Reject unknown critical rules or invalidated permissions. Record the policy actually applied. |

Every record carries its schema version and project scope. Treat fields below as required for the indicated transition unless explicitly conditional. Omitted, unknown and empty have distinct meanings. Reject incompatible major versions and unknown mutation fields. Additive read fields require consumer compatibility tests. No down-conversion may discard protected information. Keep raw inputs for authorised reprocessing under retention policy.

## Record ownership

| Record and writer | Key fields and relationships | Required checks by consumer |
|---|---|---|
| SourceArchive · ingestion | Source ID, owner, original BlobRef, asset manifest, declared provenance, rights and region | Scan exact sealed generation. Remediation creates a new input record. |
| ImportRun · admission | Attempt ID, source ID, observed route and build, configuration, conversion profile, diagnostics, lost facts and eligibility | Bind eligibility to assessed route. Recheck freshness before relying on published capabilities. |
| CanonicalScene · admission | Snapshot ID, import ID, schema, source basis, unit and origin mapping, occurrence tree, mesh and asset refs, variant, cameras, lights and materials | Validate finite transforms, references, identity, topology and conversion round trips. Never accept viewer buffers as authoritative. |
| ProtectedBaseline · baseline service | Baseline ID, immutable snapshot digest, manifest BlobRef, protected scope, camera locks, profile and signature method | Validate manifest and source correspondence. Missing critical identity blocks verification. |
| OperationPlan and Approval · policy | Plan ID and version, expected revision, baseline ID, target occurrence IDs, property and typed old/new values, asset refs, policy, confidence and evidence. Approval adds actor, scope, digest, expiry and revocation state. | Executor independently resolves evidence and checks exact scope, permission and freshness. Provider output cannot set approval. |
| SceneVersion · deterministic executor or baseline initialiser | Version ID, baseline, parent except at root, override list, approval ref for changes, actor, timestamp and revision | Resolve root plus authorised overlays. Preserve camera and manifest. Restore as a successor. |
| RenderJob and attempt · jobs | Logical ID, attempt ID, policy, estimate confirmation when applicable, version, camera, frozen dependency manifest, render profile, adapter build and publication fence | Worker uses an exclusive time-limited task lease. A retry after a terminal attempt gets a linked new attempt. |
| Artifact candidate · result intake | Attempt ID, input digest, evaluated scene capture, output BlobRef, renderer and driver builds | Private until independent verification and delivery decision. A completed image alone conveys no assurance. |
| VerificationRun · verifier | Run ID, import, baseline, revision, expected overrides, camera, comparison profile, verifier build, per-dimension outcomes, deltas and EvidenceRefs. Final run adds attempt, evaluated digest and artifact digest. | Match every join. Missing facts block PASS. Import fidelity, geometry, camera and appearance remain separately reportable. |
| UsageLedger and Audit · usage and audit modules | Event ID, job and attempt where applicable, policy, exact quantity and unit, reason, actor and related entry | Unique business effect plus consumer deduplication. Record corrections with linked reversals. Separate restricted audit from analytics. |

## Critical path example

A designer selects an oak finish for one cabinet occurrence. The browser highlights the occurrence and requests its authorised facts. The proposal identifies the slot, asset and original value. The user reviews the exact affected occurrence. Changing a shared material for every cabinet would require a new scope and approval.

| Boundary | Expected observation | Refusal or recovery |
|---|---|---|
| Plan to revision | The approved digest references baseline B, head R and only the requested slot. Execution inserts R1 and its outbox record once. | If another device advanced R, require a new review. If the response was lost, reauthorise and return the committed result for the same key. |
| Revision to job | Preflight compares resolved R1 to B. Freeze R1, texture, camera, profile and all dependencies for attempt A. | A missing asset or unapproved UV repair is reported. Never silently synthesize a replacement. |
| Job to verification | For A, the verifier reads the evaluated render input and original manifest, checks protection and compares appearance to the approved overlay. | Reject evidence for a different digest or expired verifier lease. A later edit creates a different revision and cannot retarget A. |
| Verification to delivery | Release policy checks all required dimensions, active rights, immutable lineage and A's publication fence. Authorised historical renders remain labelled with their actual revision. | Cancellation, deletion or invalidated policy prevents publication. Reconcile allowance without double settlement. |

## State and failure discipline

Retain the [five A13.2 state families](../requirements/journey-and-status-inventory.md) independently. For example, a PUBLISHED route can still produce a BLOCKED import. A COMPLETE job cannot stand in for geometry PASS. A2 plan workflow and A13.2 approval vocabulary need a signed crosswalk under AUD-H-12. Until then reject unknown or stale execution requests.

A command failure carries a stable domain code, safe message key, retry disposition, recovery action and correlation ID. Distinguish denial, unsupported content, revision conflict, capacity refusal, transient outage and missing proof. Do not retry a policy failure as transport loss. Record intent, effect and outbox together. On duplicate delivery deduplicate in the consumer transaction. Require a reconciler for abandoned blobs, lost leases, stuck reservations and deletion confirmations.

**Contract review exit.** Produce typed schemas and ERD, golden positive and negative fixtures, version migration examples, identity and precision round trips, authorisation and error tables, and concurrent replay results. Cross-check every operation against the [dependency map](../requirements/dependency-map.md). Require independent review under AUD-C-03, AUD-C-04 and AUD-H-13 before freezing interfaces.
