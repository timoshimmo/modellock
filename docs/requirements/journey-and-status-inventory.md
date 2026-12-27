# Journeys and status vocabulary

**Documented • implementation not verified.** Use Master A13.2 for canonical status values. Master A2 lists minimum states by workflow. Keep its wording separate when names or granularity differ. Module workflows, recovery steps and user stories describe intent and do not introduce new canonical API values.

[Roles and screens](role-and-screen-inventory.md) · [Source register](source-document-register.csv)

## Reading order

Follow the system journey in §8, check the mandatory branches and owners in A13.4, then consult the individual workflows below. PRD-013 supplies design stories across journeys. No release or verification outcome is implied.

[Master](#modellock-mprd-001-v13) · [001](#modellock-prd-001-v13) · [002](#modellock-prd-002-v13) · [003](#modellock-prd-003-v13) · [004](#modellock-prd-004-v13) · [005](#modellock-prd-005-v13) · [006](#modellock-prd-006-v13) · [007](#modellock-prd-007-v13) · [008](#modellock-prd-008-v13) · [009](#modellock-prd-009-v13) · [010](#modellock-prd-010-v13) · [011](#modellock-prd-011-v13) · [012](#modellock-prd-012-v13) · [013](#modellock-prd-013-v11)

**Open decision.** Master A2 names operation-plan states such as `AWAITING_APPROVAL` and `APPLIED`. A13.2 names approval states such as `PENDING_APPROVAL` and `EXECUTED`. The sources do not specify a complete mapping. Keep plan processing and approval distinct until the contract defines their relationship.

## MODELLOCK-MPRD-001 v1.3

### A13.2 Canonical status dictionary

| State family | Canonical values | Rules |
| --- | --- | --- |
| Import eligibility | BLOCKED; PREVIEW_ONLY; RENDERABLE_UNVERIFIED; RENDERABLE_VERIFIED | Eligibility is a policy outcome, not a verification dimension. Unknown critical facts cannot produce RENDERABLE_VERIFIED. |
| Render job | QUEUED; PREPARING; RENDERING; VERIFYING; COMPLETE; FAILED; CANCELLED | Terminal states are immutable per attempt. Retry creates a linked new attempt. COMPLETE requires all required release gates. |
| Verification dimension | NOT_RUN; PENDING; PASS; PASS_WITH_WARNINGS; FAIL | Each dimension (import fidelity, geometry, camera, appearance) is reported separately. Missing evidence cannot produce PASS. |
| Registry publication | DRAFT; TESTING; REVIEW; PUBLISHED; REJECTED; STALE; WITHDRAWN | Published claims are bound to a source application/version/export route/importer/profile and freshness record. |
| Operation approval | DRAFT; NEEDS_CLARIFICATION; BLOCKED; PENDING_APPROVAL; APPROVED; REJECTED; EXPIRED; EXECUTED; FAILED; ROLLED_BACK | Approval is bound to exact plan hash/version and scene revision; stale approvals cannot execute. |

Customer-facing labels may be friendlier, but must map one-to-one to the canonical API state and may not collapse a warning or pending state into a pass.

### A2. Normative user and system state models

| Workflow | Allowed states (minimum) | Transition rule / terminal behaviour |
| --- | --- | --- |
| Upload | CREATED → UPLOADING → UPLOADED → SCANNING → ACCEPTED / REJECTED / EXPIRED | Part acknowledgements and checksum are recorded; duplicate submit is idempotent; rejected files cannot enter import. |
| Import | QUEUED → PROCESSING → AUDITING → COMPLETE / PARTIAL / FAILED / UNSUPPORTED | Eligibility is separately BLOCKED / PREVIEW_ONLY / RENDERABLE_UNVERIFIED / RENDERABLE_VERIFIED; unknown critical checks never pass. |
| Operation plan | DRAFT → VALIDATING → AWAITING_APPROVAL → APPROVED / REJECTED / STALE / BLOCKED → EXECUTING → APPLIED / FAILED / ROLLED_BACK | Approval binds to exact plan and source version; edits invalidate prior approval; execution is idempotent. |
| Render job | QUEUED → PREPARING → RENDERING → VERIFYING → COMPLETE / FAILED / CANCELLED | Cannot reach COMPLETE before required verification; retries create linked attempts. |
| Verification dimension | PENDING / PASS / PASS_WITH_WARNINGS / FAIL / NOT_RUN | Missing evidence or unavailable verifier cannot produce PASS. |
| Deletion | REQUESTED → REVIEW/HOLD → DELETING → CONTENT_DELETED / RETAINED_BY_POLICY / FAILED | Customer-visible completion follows the data-class retention/deletion policy and backup/subprocessor obligations. |
| Registry publication | DRAFT → TESTING → REVIEW → PUBLISHED / REJECTED / STALE / WITHDRAWN | Published status requires profile, evidence, reviewer and freshness metadata. |

### 8. System-level user journey

1. Create or open a project and establish active context.
2. Upload a supported IFC/FBX file and companion assets.
3. Validate file integrity, dependencies, provenance and export route.
4. Import through approved adapter and build a canonical scene candidate.
5. Run import fidelity audit and show recovered, missing and unsupported content.
6. If eligible, create immutable baseline and protected-object manifest.
7. Inspect 3D scene, hierarchy, source appearance, scenes and cameras.
8. Select a source camera or create a MODELLOCK camera without modifying source.
9. Describe desired visual result through conversation.
10. AI creates a structured operation plan with targets, properties, confidence and permission class.
11. Deterministic policy validates the plan; user reviews and approves, rejects or edits.
12. Create versioned, reversible visual overrides.
13. Generate quick preview and refine within approved scope.
14. Submit review/final render to cloud GPU queue.
15. Run geometry, camera and appearance QA separately.
16. Deliver eligible image, lineage and verification report; retain history.

### A13.4 Cross-module workflow completion rules

| Workflow | Mandatory branches to specify and test | Owner modules |
| --- | --- | --- |
| Upload/import | Interrupted upload, invalid signature, unsupported schema/route, missing asset, parser timeout, partial recovery, retry and duplicate submission. | PRD-002/003/012 |
| Scene/workspace | No camera, multiple scenes, unsupported entities, unknown object IDs, selection mismatch, stale scene version and source re-import. | PRD-004/005 |
| AI operation | Ambiguous target, low confidence, invalid operation, prompt injection, stale approval, revoked permission, provider timeout and execution rollback. | PRD-005/006/007 |
| Rendering | Queue full, insufficient GPU memory, estimate unavailable, cancellation race, worker interruption, retry, verification timeout and output expiry. | PRD-008/009/010 |
| Account/privacy | Concurrent edits, session revocation, access request, consent revocation, deletion hold, backup/subprocessor completion and support access expiry. | PRD-001/011/012 |
| Design system | Token missing, component exception, contrast regression, viewport overflow, keyboard-only path, screen-reader announcement and theme persistence. | PRD-013 + all visible modules |

### 9.5 Required UI states

Empty project/no model; upload progress/retry; malformed or unsupported file; partial import and missing dependency; import ready/warning/blocked; no/multiple cameras; AI thinking/clarification/proposal; approval pending/approved/rejected/stale; render queued/preparing/rendering/verifying/complete/failed/cancelled; geometry pass/warning/failure; appearance warning; offline/session expired; deletion pending/complete.

## MODELLOCK-PRD-001 v1.3

### 4. Primary workflow

1. Authenticate
2. Create/open project
3. Load source model, conversation and workspace state
4. Continue on another device
5. Archive or request deletion

### 4.1 User stories

| Story ID | User story |
| --- | --- |
| US-IAM-001 | As an architectural professional, I want to create and recover a secure account so that my projects and source models remain associated with my identity. |
| US-IAM-002 | As a project owner, I want to create, name, reopen and archive projects so that each client/design assignment has persistent context. |
| US-IAM-003 | As a project owner, I want to continue the same project on phone and laptop so that I do not need to re-upload or repeat instructions. |

### 7. Error handling and recovery

Expired session: preserve safe draft input, require re-authentication
Unauthorised access: deny without confirming sensitive project metadata
Deletion hold: explain pending state
Network interruption: do not claim server persistence before acknowledgement

## MODELLOCK-PRD-002 v1.3

### 4. Primary workflow

1. Select project and upload
2. Validate file and dependencies
3. Capture provenance
4. Route through approved adapter
5. Build canonical scene candidate
6. Run import QA
7. Show audit and rendering eligibility

### 4.1 User stories

| Story ID | User story |
| --- | --- |
| US-ING-001 | As a designer, I want to upload a supported IFC/FBX file and companion assets so that MODELLOCK can inspect the actual source model. |
| US-ING-002 | As a designer, I want to see provenance, missing dependencies and import warnings so that I understand what was recovered before rendering. |
| US-ING-003 | As a compatibility engineer, I want unsupported routes and transient processing failures distinguished so that retries do not imply unsupported files are valid. |

### 7. Error handling and recovery

Unsupported schema: explain and do not invoke unapproved adapter
Missing texture: list dependency and recovery options
Corrupt file: reject with diagnostic code
Worker timeout: separate retryable infrastructure error
Unit/axis ambiguity: require validation before dimensional fidelity claim

## MODELLOCK-PRD-003 v1.3

### 4. Primary workflow

1. Customer selects application/version/format
2. Views published status
3. Tester creates record using authorised corpus
4. Validation run captures results
5. QA reviews evidence
6. Publisher updates customer-facing status

### 4.1 User stories

| Story ID | User story |
| --- | --- |
| US-REG-001 | As a customer, I want to check my exact source application, version and export format so that I can understand the validated workflow before upload. |
| US-REG-002 | As a compatibility tester, I want to record route-specific test results and evidence so that support claims are based on repeatable tests. |
| US-REG-003 | As an authorised publisher, I want to review and publish status changes while preserving test history so that customer-facing compatibility information remains trustworthy. |

### 7. Error handling and recovery

Missing provenance blocks validated status unless exception approved
Stale importer build flags retest
Conflicting test results remain separately recorded
Unavailable route is unsupported for the tested version, not passed

## MODELLOCK-PRD-004 v1.3

### 4. Primary workflow

1. Open validated import
2. Load canonical scene
3. Inspect hierarchy and objects
4. Select object and inspect
5. Select scene/variant and camera
6. Create camera if required
7. Persist workspace state

### 4.1 User stories

| Story ID | User story |
| --- | --- |
| US-SCN-001 | As a designer, I want to inspect the imported object hierarchy and select an object in the tree or viewport so that I can identify the correct scene element. |
| US-SCN-002 | As a designer, I want to distinguish scenes, variants and cameras so that I render the intended view without confusing camera nodes with independent scenes. |
| US-SCN-003 | As a designer, I want to create a MODELLOCK camera when none is usable so that I can frame a render without modifying the source baseline. |

### 7. Error handling and recovery

Unmapped object: flag uncertainty and restrict unsafe targeting
No camera: provide camera setup flow
Unsupported scene construct: disclose gap
Viewport load failure: retain project state and provide recovery

## MODELLOCK-PRD-005 v1.3

### 4. Primary workflow

1. Complete import audit
2. Create baseline and manifest
3. Protect objects and camera
4. Validate operation permissions
5. Apply approved appearance override
6. Compare scene to baseline
7. Block/revert unauthorized change
8. Issue separate outcome report

### 4.1 User stories

| Story ID | User story |
| --- | --- |
| US-GEO-001 | As a designer, I want MODELLOCK to report import fidelity before making a geometry-verified claim so that export/import losses are not hidden. |
| US-GEO-002 | As a designer, I want protected scene state checked after every approved operation so that unauthorized changes are blocked or clearly reported. |
| US-GEO-003 | As a QA engineer, I want geometry, camera and appearance outcomes reported separately so that a pass in one dimension is not misrepresented as a pass in another. |

### 7. Error handling and recovery

Insufficient import data: no geometry verified claim
Unknown object mapping: unresolved status
Tolerance breach: fail and retain diff evidence
Verification service unavailable: pending/unverified, never pass by default
Creative change segregated from Strict Render lineage

## MODELLOCK-PRD-006 v1.3

### 4. Primary workflow

1. User asks question/change
2. Resolve active project context
3. Retrieve canonical scene facts
4. Generate structured plan
5. Validate target, permission and dependency
6. User reviews and approves/edits/rejects
7. Deterministic executor applies approved plan and records version

### 4.1 User stories

| Story ID | User story |
| --- | --- |
| US-AI-001 | As a designer, I want to describe a visual change conversationally so that MODELLOCK can identify the likely scene targets and explain uncertainty. |
| US-AI-002 | As a designer, I want to inspect and edit a structured operation plan before approval so that I control exactly which objects and properties change. |
| US-AI-003 | As a designer, I want approved operations bound to a plan version and reversible result so that stale or unapproved instructions cannot silently execute. |

### 7. Error handling and recovery

Ambiguous target: ask user to select
Stale context: require refresh/reconfirmation
Invalid plan: reject before execution
Provider timeout: retain request and show retry
Permission denial: explain applicable product rule
Do not claim completion until executor confirms

## MODELLOCK-PRD-007 v1.3

### 4. Primary workflow

1. Audit source appearance
2. Classify completeness
3. Choose preserve/enhance/complete/replace
4. AI proposes variant
5. Review target/UV/scale warnings
6. Preview and approve
7. Save reversible override and reuse

### 4.1 User stories

| Story ID | User story |
| --- | --- |
| US-MAT-001 | As a designer, I want to inspect the source materials, textures and lights so that existing styling is preserved before enhancement. |
| US-MAT-002 | As a designer, I want to preview a proposed material/texture variant on identified objects so that I can approve mapping and scale before application. |
| US-MAT-003 | As a designer, I want lighting additions and displacement effects disclosed and controlled so that appearance enhancements do not silently change the design profile. |

### 7. Error handling and recovery

Missing texture: retain reference and show recovery
Unsupported shader: preserve recoverable values and disclose loss
Invalid UV/non-tileable texture: warn and require preview/approval
Incorrect target: rollback assignment and record issue
Renderer lacks channel: disclose limitation

## MODELLOCK-PRD-008 v1.3

### 4. Primary workflow

1. Select scene/camera/version/profile
2. Validate import and operations
3. Prepare camera-specific scene
4. Queue GPU job
5. Render progressive/review/final
6. Record performance and cost
7. Run verification handoff
8. Release output or show failure/pending

### 4.1 User stories

| Story ID | User story |
| --- | --- |
| US-RND-001 | As a designer, I want to select a camera, version and quality tier so that the render uses the intended approved scene state. |
| US-RND-002 | As a designer, I want to see queue, progress, failure and cancellation states so that I understand what is happening to each render job. |
| US-RND-003 | As an operator, I want GPU resources and render costs measured by job so that capacity and unit economics can be managed. |

### 7. Error handling and recovery

GPU memory exhausted: classify and offer safe lower-tier/recovery
Unsupported shader: show limitation
Worker termination: retain logs and bounded retry
Queue overload: show queued state
Verification failure: withhold verified status

## MODELLOCK-PRD-009 v1.3

### 4. Primary workflow

1. Open history
2. Select scene/version/camera
3. Review instruction and approvals
4. Compare outputs
5. Restore prior valid state as new version
6. Download image/report
7. Continue with another camera/revision

### 4.1 User stories

| Story ID | User story |
| --- | --- |
| US-VER-001 | As a designer, I want every render linked to its source version, camera, approved operations and verification report so that its provenance is inspectable. |
| US-VER-002 | As a designer, I want to compare renders and restore a prior valid state as a new version so that I can recover without destroying history. |
| US-VER-003 | As a project owner, I want to download the completed image and report so that I can use the approved deliverables externally. |

### 7. Error handling and recovery

Incomplete artifact: not downloadable as final
Restore target failing verification: cannot become verified current state
Missing lineage: flag for investigation
Unauthorised download: deny and audit

## MODELLOCK-PRD-010 v1.3

### 4. Primary workflow

1. View plan/allowance
2. Request render
3. Check entitlement and limits
4. Show estimate if reliable
5. Confirm render
6. Record actual usage
7. Update ledger and status

### 4.1 User stories

| Story ID | User story |
| --- | --- |
| US-BILL-001 | As a customer, I want to see my plan, entitlements and render allowance so that I understand what I can use. |
| US-BILL-002 | As a customer, I want to see an estimate when it can be measured before a costly render so that I can make an informed decision. |
| US-BILL-003 | As a billing operator, I want idempotent usage records and visible adjustments so that retries and failed jobs do not create duplicate or unexplained charges. |

### 7. Error handling and recovery

Payment provider unavailable: no false activation
Webhook duplicate/stale: idempotent handling
Estimate unavailable: say so; apply safeguards
Retry: avoid duplicate deductions
Past-due: apply documented policy

## MODELLOCK-PRD-011 v1.3

### 4. Primary workflow

1. Internal user authenticates
2. Select operational area
3. View permitted records/telemetry
4. Investigate or update record
5. Log support resolution
6. Review health and funnel metrics

### 4.1 User stories

| Story ID | User story |
| --- | --- |
| US-ADM-001 | As an operations administrator, I want to monitor import and render jobs without exposing customer model content by default so that I can diagnose service health safely. |
| US-ADM-002 | As a registry publisher, I want to manage evidence and published compatibility statuses according to role so that customer support claims remain governed. |
| US-ADM-003 | As a product analyst, I want versioned, privacy-aware workflow events so that I can measure activation, quality, reliability and feedback. |

### 7. Error handling and recovery

Analytics delay must not falsely fail user workflow
Denied log access remains audited
Event schema changes are versioned
Support file access without reason is blocked

## MODELLOCK-PRD-012 v1.3

### 4. Primary workflow

1. Classify data
2. Apply access controls
3. Store/process with approved services
4. Record sensitive access
5. Apply retention/deletion
6. Handle privacy/security request
7. Verify deletion and provider handling

### 4.1 User stories

| Story ID | User story |
| --- | --- |
| US-SEC-001 | As a customer, I want my source models, conversations and renders isolated from other accounts so that my confidential work remains private. |
| US-SEC-002 | As a customer, I want to request data deletion and control optional training consent so that I control the use and lifecycle of my data. |
| US-SEC-003 | As a security owner, I want privileged access, provider processing and retention actions auditable so that risks can be investigated and governed. |

### 7. Error handling and recovery

Provider lacks no-training terms: do not send confidential content before review
Deletion pending: show status/hold
Suspicious upload: quarantine
Authorisation service unavailable: fail closed

## MODELLOCK-PRD-013 v1.1

### 12. User stories

| Story ID | User story |
| --- | --- |
| US-BDS-001 | As a first-time user, I want a clear and professional onboarding experience so that I understand what MODELLOCK does and what file workflow to begin with. |
| US-BDS-002 | As a professional user, I want the interface to communicate source fidelity and verification states clearly so that I can trust what has and has not been checked. |
| US-BDS-003 | As a phone user, I want to inspect a scene, approve a visual plan and review a render without needing to switch to a laptop for essential actions. |
| US-BDS-004 | As a developer, I want approved tokens and documented reusable components so that UI implementation is consistent and estimable. |
| US-BDS-005 | As a QA engineer, I want every important screen state and accessibility behaviour specified so that visual and functional quality can be verified. |
| US-BDS-006 | As a brand/product owner, I want versioned identity assets and design rules so that marketing, product and documentation remain consistent. |
