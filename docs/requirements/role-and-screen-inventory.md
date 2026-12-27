# Product roles, screens and components

**Documented • implementation not verified.** Use the Master authority model for decision rights, PRD-013 for shared design, then the module for local interactions. Product actors and engineering delegation briefs serve different purposes. A persona alone grants no permission.

[Journeys and status vocabulary](journey-and-status-inventory.md) · [Source register](source-document-register.csv)

## How to find a surface

Start with the stable IDs and owners in PRD-013 A1. Compare §6.1 and §8 for shared hierarchy and component states, then review the owning module’s §2, A1 and C1 together. Local surface names remain as written where the source gives no stable ID. Similar labels do not establish a one-to-one mapping.

[Master](#modellock-mprd-001-v13) · [013](#modellock-prd-013-v11) · [001](#modellock-prd-001-v13) · [002](#modellock-prd-002-v13) · [003](#modellock-prd-003-v13) · [004](#modellock-prd-004-v13) · [005](#modellock-prd-005-v13) · [006](#modellock-prd-006-v13) · [007](#modellock-prd-007-v13) · [008](#modellock-prd-008-v13) · [009](#modellock-prd-009-v13) · [010](#modellock-prd-010-v13) · [011](#modellock-prd-011-v13) · [012](#modellock-prd-012-v13)

**Open decision.** PRD-013 A1 lists people for some ownership entries, including BRD-001. Preserve those entries without inventing a module assignment. Master A13.3 requires separate work to specify resource permissions.

## MODELLOCK-MPRD-001 v1.3

### A13.3 Canonical role and decision-right model

| Role ID | Primary authority | Limits / separation of duties |
| --- | --- | --- |
| ROLE-OWNER | Owns projects, source models, approvals, renders, export/deletion requests. | May only access owned or explicitly shared resources; cannot publish compatibility claims or change platform security policy. |
| ROLE-BILLING | Manages plan/allowance and payment data where paid release is approved. | Commercial authority does not grant model-content access. |
| ROLE-TESTER | Creates immutable compatibility test runs and attaches authorised evidence. | Cannot publish or edit historical test evidence. |
| ROLE-PUBLISHER | Reviews and publishes customer-facing compatibility status. | Must have evidence/profile/reviewer metadata; cannot alter immutable test runs. |
| ROLE-SUPPORT | Investigates customer support cases using permitted metadata. | Content access requires time-bound, reason-coded approval and audit. |
| ROLE-ADMIN | Manages platform configuration and role assignment. | Privileged actions are audited; cannot override geometry verification. |
| ROLE-SECURITY | Owns security/privacy policy and may block unsafe processing or release. | Cannot silently grant product/content access without the privileged-access procedure. |
| ROLE-PRODUCT | Owns product scope, requirements and priority. | Cannot unilaterally approve security/legal or technical controls. |
| ROLE-DESIGN | Owns brand identity, shared visual system, UX standards and design sign-off. | Cannot unilaterally change product strategy, scope or backend/security policy. |
| ROLE-ENGINEERING | Owns technical contracts, architecture and implementation. | Cannot unilaterally change customer-facing product scope or brand direction. |
| ROLE-QA | Owns test design, evidence, defect disposition and release verification. | Cannot waive Critical defects without documented authorised risk acceptance. |

The role list is a logical authority model. Actual RBAC groups, permission scopes and resource-level grants must be specified in PRD-001/011/012 and approved before pilot.

### 5. User roles and permission model

| Role | Core capability | Restriction |
| --- | --- | --- |
| Individual project owner | Create projects; upload; inspect; approve; render; download; manage own project data. | No access to another owner’s project or internal registry controls. |
| Future studio administrator | Potential future organisation owner/member manager. | Studio collaboration not MVP. |
| Compatibility tester | Create test runs, attach evidence and document limitations. | Cannot publish public status unless separately authorised. |
| Registry reviewer/publisher | Review and publish validated compatibility records. | Cannot rewrite immutable historical test runs. |
| Support operator | Inspect permitted operations metadata and assist customers. | Customer file access must be justified and audited. |
| System administrator | Manage authorised operational configuration and roles. | Privileged actions are audited. |
| Chief Brand Identity / Digital Product Design Director | Brand identity, voice, visual language, themes, tokens, component library, screen UX, accessibility and design QA. | Owns shared design system and design sign-off; cannot unilaterally change product strategy or approved scope. |

### 5.1 AI permission ladder

| Action | Default rule |
| --- | --- |
| Read / inspect | Allowed against authorised canonical scene and diagnostics. |
| Recommend | Allowed; no scene mutation. |
| Propose operation | Allowed as a structured, inspectable plan. |
| Apply operation | Explicit user approval required by default. |
| Repeat approved operation | Only under a scoped, revocable reusable permission. |
| Modify protected geometry / locked camera | Blocked in Strict Render; separate labelled Creative permission and new version required. |

### A3. User roles and decision rights

| Role | Primary job | Decision rights / limits |
| --- | --- | --- |
| Professional user / project owner | Create and manage projects; inspect, approve and render. | Owns project content and approves scene-changing operations; cannot access another owner’s data. |
| Purchaser / billing owner (pilot may be same person) | Selects plan/entitlement and manages usage. | Commercial role is not assumed to be distinct until customer research validates studio purchasing. |
| Compatibility tester | Runs route-specific validation. | Can create immutable tests and attach evidence; cannot publish without publisher role. |
| Registry reviewer/publisher | Reviews and publishes compatibility claims. | Requires evidence/profile and records reviewer/time; cannot alter historical test runs. |
| Operations/support operator | Monitors services and resolves incidents. | No implicit model-content access; time-bound, reason-coded access only when approved. |
| Security/privacy owner | Approves processing, retention and privacy controls. | Can block provider/data route or production release when controls are not met. |

### A4. Screen-level product design requirements

| Screen | Minimum information hierarchy | Critical interactions/states |
| --- | --- | --- |
| Project dashboard | Owned projects, project status, last activity, create/open/archive. | Empty/loading/error states; project privacy; last-write timestamp. |
| Upload and provenance | Accepted schemas, file size policy, companion asset package, provenance fields. | Progress/resume, scan, reject, missing dependency, unsupported route. |
| Import audit | Recovered vs unavailable elements, units, identity, materials, cameras, warnings and eligibility. | Blocked/preview-only/renderable states; warning details and recovery actions. |
| 3D workspace | Scene/variant and camera controls, viewport, object tree and inspector. | Selection synchronisation, source vs MODELLOCK camera, unsupported constructs. |
| Conversation and plan review | Active project/version, targets, proposed property values, confidence/evidence, permission. | Clarify, edit, approve, reject, stale, blocked and execution failure. |
| Render setup/queue | Scene version, camera, render profile, estimate, queue and progress. | Submit confirmation, cancel, retry, queued, failed, verifying. |
| Verification report | Import fidelity, geometry, camera and appearance QA as separate dimensions. | PASS/WARN/FAIL/PENDING; expandable diff and evidence. |
| History/gallery | Renders, revisions, camera, scene version, status, download. | Compare, restore-as-new-version, expired link and deletion states. |
| Compatibility registry | Application/version/exporter/format, published profile, status and limitations. | Search, filter, detail, stale and route-unavailable states. |
| Usage/settings/privacy | Entitlements, usage ledger, consent, export/deletion and support. | Pilot/no-payment state, limit reached, consent revoke, deletion held/completed. |

### 9.1 Workspace information architecture

| Area | Required content and behaviour |
| --- | --- |
| Project navigation | Projects, source models, conversations, reference files, saved materials, saved views, render history and verification. |
| 3D viewport/image viewer | Orbit/zoom, object selection, scene/camera switching and original/rendered comparison. |
| Conversation panel | Instructions, uploads, follow-ups, grounded answers, change proposals and status. |
| Contextual inspector | Object name/class, dimensions, protection, source/proposed material, light/camera details and warnings. |
| Render/version history | Compare versions, restore valid state, inspect originating approvals and verification reports. |
| Brand and theme settings | Approved light/dark themes, user preference, accessible theme switch and brand mark usage. |
| Marketing/help/email/document surfaces | Approved wordmark, voice/tone, imagery/iconography and consistent product claims; responsive, accessible and version-controlled. |

### 9.2 Responsive behaviour

| Phone | Laptop |
| --- | --- |
| Conversation-first; file upload; full-screen 3D preview; touch orbit/zoom; camera picker; approval cards; render status; report; compare/download. | Persistent project navigation; larger viewport; contextual inspector; material panel; camera controls; render gallery and detailed verification. |
| Bottom sheets, collapsible panels and full-screen viewport; essential workflow remains available. | Multi-panel workspace; panels collapsible; no local GPU required for authoritative final render. |

## MODELLOCK-PRD-013 v1.1

### A1. Stable screen and surface register

| Screen ID | Screen/surface | Minimum design specification | Owning PRD |
| --- | --- | --- | --- |
| BRD-001 | Brand guidelines / identity | Brand story, positioning, personality, voice and logo usage. | Founder + Design Director |
| AUTH-001 | Login / registration / recovery | Account entry, form states, recovery, session expiry. | PRD-001 |
| ONB-001 | Onboarding | Explain model-grounded workflow, supported route limitations and create first project. | PRD-001 |
| PROJ-001 | Projects dashboard | Owned projects, status, activity, create/open/archive. | PRD-001 |
| FILE-001 | Upload / provenance | Formats, export provenance, companion assets, progress/resume/reject. | PRD-002 |
| FILE-002 | Import audit | Recovered/missing content, route, eligibility, warning and remediation. | PRD-002/005 |
| REG-001 | Customer compatibility directory | Application/version/format filter and published capability profile. | PRD-003 |
| REG-002 | Internal registry test/publish | Test-run entry, evidence review, publish/stale/withdraw. | PRD-003/011 |
| SCN-001 | 3D workspace | Viewport, object tree, scene/variant and camera controls. | PRD-004 |
| SCN-002 | Object inspector | Object identity, transforms, source properties, lock state and warnings. | PRD-004/005 |
| CHAT-001 | Conversation | Context, instruction history, attachments, streaming and clarifications. | PRD-006 |
| CHAT-002 | Operation plan / approval | Targets, proposed values, confidence, permission, approve/reject/stale. | PRD-006/005 |
| MAT-001 | Materials and lighting inspector | Material variant, PBR maps, UV/scale, lights and environment. | PRD-007 |
| RND-001 | Render setup and queue | Camera, profile, estimate/allowance, queue, progress and cancel. | PRD-008/010 |
| VER-001 | Verification report | Import, geometry, camera and appearance outcomes with evidence. | PRD-005/009 |
| HIST-001 | History and gallery | Versions, lineage, comparison, restore-as-new and download. | PRD-009 |
| BILL-001 | Usage and entitlement | Pilot allowance, ledger, limits and paid states only if enabled. | PRD-010 |
| PRIV-001 | Privacy and settings | Theme preference, consent, data export/deletion, support request. | PRD-001/012 |
| OPS-001 | Admin and operations | Role-controlled job, registry, incident and support views. | PRD-011 |

Each screen specification must include: user goal/JTBD; entry conditions; information hierarchy; annotated layout; components and token references; primary/secondary/destructive actions; interaction and transition behaviour; all relevant empty/loading/error/disabled/pending/success states; responsive variants; keyboard/touch/screen-reader behaviour; content/claim rules; analytics events; and linked FR/QA IDs. The register is an inventory, not a substitute for approved wireframes or high-fidelity designs.

### 6. Information architecture and navigation

| Global area | Core sections | Navigation requirement |
| --- | --- | --- |
| Application shell | Brand mark, project selector, primary navigation, help, account menu. | Persistent, predictable and adaptable to screen size. |
| Projects | All projects, recent activity, archived projects, create project. | Clear ownership, status and empty-state actions. |
| Project workspace | Overview, models/imports, scenes/views, conversation, materials, renders/history, verification. | Current project context visible; avoid duplicating features in multiple navigation trees. |
| Compatibility registry | Application directory, format filter, validation details and known limitations. | Accessible public view; internal controls separately authorised. |
| Account/settings | Profile, preferences, theme, privacy/consent, usage and subscription. | User settings remain distinct from project controls. |
| Administration | Registry management, job monitoring, support, analytics and design-system governance where authorised. | Role-gated and visually consistent with the product shell. |

### 6.1 Core screen inventory

| Screen | Minimum visual hierarchy | Critical interaction/state |
| --- | --- | --- |
| Marketing / product landing | Product proposition, supported workflow, evidence-based benefits, use cases, CTA and limitations. | Responsive navigation, accessible forms and verified claims. |
| Authentication | Brand lockup, clear task title, inputs, recovery links, privacy note. | Validation, disabled/loading, error and success. |
| Onboarding | Product purpose, supported file routes, project setup and first safe action. | Skip/return, progress and contextual help. |
| Project dashboard | Create/open project, recent projects, status, last activity and usage where applicable. | Empty/loading/error/archive/delete. |
| Upload/import | Accepted file formats, provenance, companion assets, progress and import status. | Resume/retry, rejected file and missing dependency. |
| 3D workspace | Viewport, object tree, scene/camera selector, inspector and persistent chat. | Selection sync, loading, unsupported constructs and viewport error. |
| Change-plan review | Target objects, highlight, proposed changes, unchanged properties, confidence and risk. | Approve/edit/reject/clarify/stale/blocked. |
| Material/lighting editor | Source vs proposed look, variant controls, preview and mapping status. | Missing UV/texture, incompatible map, approval and rollback. |
| Render setup/queue | Selected model version, scene, camera, quality profile, estimated usage and queue. | Submit/cancel/retry/queued/rendering/verification/failed. |
| Render gallery/report | Image, metadata, version lineage, geometry/camera/appearance results and warnings. | Compare, download, restore-as-new-version and stale link. |
| Compatibility registry | Search, filters, app/version/export path, status, capabilities and limitations. | Loading/no results/stale/unvalidated/internal-only. |
| Usage/billing/settings | Entitlements, render ledger, billing status, preferences, theme and privacy. | Limit reached, pilot entitlement, payment error and consent revoke. |
| Admin console | Registry workflow, job status, diagnostics, user support context and analytics. | Role denied, audited action, stale data and service outage. |

### 8. Component library requirements

All production UI must use approved shared components or documented, reviewed exceptions. The component library must define appearance, anatomy, dimensions, typography, token usage, responsive behaviour, interaction, states, accessibility semantics and usage guidance.

| Component family | Required variants / states | Behaviour and design specification |
| --- | --- | --- |
| Buttons | Primary, secondary, tertiary/ghost, destructive, icon-only; default, hover, focus, active, disabled, loading. | Define height/size variants, label/icon spacing, hit target, focus ring, loading label and disabled semantics. |
| Inputs | Text, search, number, password, textarea, file/path metadata. | Label, helper text, hint, required/optional, error, success, disabled, read-only and autofill. |
| Selects/tabs | Dropdown, multi-select, segmented control, tabs. | Keyboard navigation, selected/disabled state, overflow and mobile adaptation. |
| Navigation | Top bar, sidebar, breadcrumbs, project switcher, bottom navigation where appropriate. | Active item, collapsed/expanded, responsive transformation and focus order. |
| Cards/panels | Project card, status card, inspector panel, metric card. | Defined density, hierarchy, selectable/interactive variants and empty states. |
| Tables/data grids | Registry, object/property inventory, usage ledger, admin table. | Column sizing, sort/filter/search, responsive overflow, row selection, pagination and accessible headers. |
| Dialogs/modals | Confirmation, approval, warning, destructive action, detail. | Focus trap, escape/close policy, initial focus, return focus and mobile bottom-sheet option. |
| Feedback | Toast, inline alert, banner, progress, skeleton, tooltip. | Severity, persistence, dismissibility, announcements and actionable recovery. |
| Upload/file management | Dropzone, upload row, dependency list, file status, retry. | Drag/drop plus file-picker alternative, progress, cancel, retry and clear rejection reason. |
| 3D workspace | Viewport toolbar, object tree, property inspector, camera/scene picker. | Selection sync, active camera, locked/unlocked visual state and touch/keyboard controls. |
| AI conversation | Message, composer, attachment chip, clarification prompt, operation-plan card. | Streaming, interruption, retry, context binding, source citations/scene references and accessible announcements. |
| Approval/verification | Approval card, geometry status, camera status, appearance QA, evidence expansion. | Distinct PASS/WARN/FAIL/PENDING; never communicate status by colour alone. |
| Rendering | Profile picker, queue item, progress, render preview, gallery tile. | Profile version, estimate, queue state, cancellation, verification gating and download affordance. |

### 4.5 Brand application surfaces

| Surface | Required brand application | Scope |
| --- | --- | --- |
| Marketing website | Brand story, approved positioning, product imagery, typography, calls to action and trust language. | Design direction now; page build planned separately. |
| Login / registration / onboarding | Wordmark, endorsement, voice, theme and accessible form patterns. | Pilot MVP. |
| Application shell and dashboard | Navigation, project cards, empty states, global controls and status patterns. | Pilot MVP. |
| 3D workspace and conversation | Dense professional workspace with restrained brand accents and clear mode/status signals. | Pilot MVP. |
| Public compatibility registry | Readable data tables, filters, statuses and limitation language. | Pilot MVP. |
| Billing and usage | Clear plan, credit, usage and limit language without dark patterns. | Pilot MVP / payment scope gated. |
| Product emails and notifications | Consistent tone, typography, accessible links and status clarity. | Pilot MVP essentials. |
| Help, support and documentation | Clear information hierarchy, diagrams and brand lockup. | Pilot MVP essentials. |
| Investor / presentation materials | Approved identity and positioning assets. | Brand toolkit output; separate materials governed by their own briefs. |

### 2.2 Target audience and design context

Primary: architects and interior designers who already use AI for visualisation and need the actual design preserved.
Secondary: architectural visualisation freelancers, smaller studios and rendering agencies.
Users may be expert in architecture and modelling but vary in rendering, BIM interoperability and AI proficiency.
Core work occurs across large 3D scenes, detailed object selections, source files, cameras, material changes, approvals and rendered outputs.
Phone is a real working surface for essential tasks, not a notifications-only companion; laptop provides the expanded multi-panel workspace.

### 9. Responsive and cross-device requirements

| Requirement | Normative behaviour | Acceptance criterion |
| --- | --- | --- |
| BDS-FR-001 Responsive layout | Layouts adapt to phone, tablet and laptop; no essential workflow is reduced to notifications only. | Given a supported viewport, navigation and primary tasks remain reachable without horizontal page scrolling, except intentional data/viewport canvases with accessible alternatives. |
| BDS-FR-002 Workspace adaptation | On phone, use conversation-first layout, full-screen viewport and bottom sheets/collapsible panels. On laptop, use flexible multi-panel workspace. | Given the same project on phone and laptop, project context, conversation, approvals, renders and verification records are consistent. |
| BDS-FR-003 Touch and pointer | Controls support touch and pointer without hover-only essential actions. | All critical actions are available through touch/keyboard and have documented hit targets. |
| BDS-FR-004 Responsive testing | Critical screens are tested at approved viewport matrix and at intermediate widths. | QA records layout, overflow, focus and task completion across supported devices. |

### 10. Accessibility and inclusive design

Proposed minimum target: WCAG 2.2 Level AA for customer-facing web interfaces, subject to Product/Engineering approval and any applicable legal requirements. Accessibility is a release criterion, not a later polish task.
Text, controls, focus indicators and meaningful graphics meet applicable contrast requirements in both themes.
Colour is never the sole means of communicating geometry status, compatibility status, errors, selection or approval.
All functions are keyboard operable with logical focus order, visible focus and accessible names/roles/states.
Forms expose labels, instructions, required state and programmatically associated errors.
Dialogs manage focus, preserve keyboard context and return focus appropriately when closed.
Dynamic rendering, upload and AI states are announced without flooding assistive technologies.
3D viewport interactions have accessible alternative controls and textual scene/object information for essential tasks.
Motion supports reduced-motion settings; no flashing or motion that obstructs essential work.
Charts, diagrams, exported reports and image previews provide meaningful labels or textual summaries where required.

## MODELLOCK-PRD-001 v1.3

### 2. Users and roles

- Individual professional / project owner
- Internal support or operations administrator
- Future studio owner role (extension point only)

### A1. Outcome and UX specification additions

Make identity, ownership, project continuity and lifecycle behaviours unambiguous and enforceable.

| Screen / surface | Required content and behaviour |
| --- | --- |
| Sign-in and recovery | Identity-provider handoff, account state, error/retry, recovery and session-expiry messages. |
| Project dashboard | Owned projects, status, recent activity, create/open/archive actions; no cross-owner project discovery. |
| Project details/settings | Project name/metadata, active source model, selected scene/camera, retention/deletion request status. |
| Deletion request | Impact summary, dependent data categories, hold status, confirmation and progress/result. |
| Support access audit | Internal-only access request/reason/approval/result; customer content remains hidden by default. |

### C1. Feature-specific screen and interaction requirements

| Screen / component | Required design behaviour | States / accessibility |
| --- | --- | --- |
| Authentication and recovery | Brand lockup, form title, labelled inputs, helper/error text, privacy notice and recovery action. | Light/dark, focus, invalid, disabled, loading and success. |
| Onboarding | Explain model-grounded workflow, supported file routes, first project action and help. | Progress, skip/resume, accessible illustrations and concise copy. |
| Project dashboard | Project cards, create/open/archive, status, activity and usage context. | Empty/loading/error/archive/delete; ownership visible. |
| Profile/settings | Profile, theme preference, privacy/consent and account actions. | Confirmation for destructive actions; theme change preserves state. |

## MODELLOCK-PRD-002 v1.3

### 2. Users and roles

- Architect/interior designer uploading a source model
- Visualisation professional preparing files
- Compatibility engineer

### A1. Outcome and UX specification additions

Make the supported input envelope, import states, provenance and recovery behaviour implementable.

| Screen / surface | Required content and behaviour |
| --- | --- |
| Upload entry | Accepted format/schema list, maximum size, companion asset guidance, project target and upload progress. |
| Provenance form | Source application/version, exporter/plugin, format/schema, export options; user-supplied vs detected values must be distinguishable. |
| Asset dependency review | Present missing/unreadable dependencies and supported recovery actions without silently substituting assets. |
| Import status and audit | Queued/processing/complete/partial/failed, recovered content, limitations, rendering eligibility and retry action. |
| Failure detail | Stable diagnostic code, plain-language explanation, recoverable action and support reference ID. |

### C1. Feature-specific screen and interaction requirements

| Screen / component | Required design behaviour | States / accessibility |
| --- | --- | --- |
| Upload / dropzone | Accepted formats, provenance, companion assets, size constraints and secure handling note. | File picker and drag/drop; progress, pause/resume if supported, cancel and rejection. |
| Import audit | Recovered/missing/unavailable items, route, status, warning severity and next action. | No green-only pass signal; blocked/partial/ready states. |

## MODELLOCK-PRD-003 v1.3

### 2. Users and roles

- Customer checking support before export
- Compatibility tester
- QA reviewer
- Registry publisher

### A1. Outcome and UX specification additions

Make every compatibility claim specific, evidence-backed, searchable, reviewable and freshness-controlled.

| Screen / surface | Required content and behaviour |
| --- | --- |
| Customer registry directory | Application, exact version/build, format, export route and published status; filters and last-validation date. |
| Compatibility detail | Exporter route, schema/options, capabilities tested, known limitations, MODELLOCK importer build and validation profile. |
| Internal test-run editor | Test file/corpus, permission, environment, adapter build, result dimensions, notes and evidence. |
| Review and publication | Reviewer decision, rejected/published state, history and public-facing summary. |
| Regression dashboard | Stale records, triggering importer/adapter/renderer change, retest owner and due state. |

### C1. Feature-specific screen and interaction requirements

| Screen / component | Required design behaviour | States / accessibility |
| --- | --- | --- |
| Customer registry | Application, version, exporter route, format, status, tested capabilities and known limitations. | Search/filter/no results/stale/unvalidated; clear text status. |
| Internal registry management | Test records, evidence, review status, publication and audit history. | Role-gated actions, confirmation, private evidence and validation warnings. |

## MODELLOCK-PRD-004 v1.3

### 2. Users and roles

- Architect/designer inspecting a scene
- Visualiser selecting objects/cameras
- AI assistant reading scene context
- Engineer diagnosing import limitations

### A1. Outcome and UX specification additions

Make scene representation, object identity, transforms, viewport and camera behaviour unambiguous.

| Screen / surface | Required content and behaviour |
| --- | --- |
| Scene workspace | Project/source identity, scene/variant selector, camera selector, viewport toolbar and loading/unsupported-content state. |
| Scene explorer | Hierarchical objects, source classification, visibility state and selection/highlight synchronisation. |
| Object inspector | Stable object ID, source IDs, class, dimensions, transforms, source material and protection state; unavailable values labelled. |
| Camera manager | Source cameras distinguished from MODELLOCK-created cameras; projection and lock state visible. |
| Scene audit panel | Counts, unit/coordinate basis, unsupported constructs and recovery warnings. |

### C1. Feature-specific screen and interaction requirements

| Screen / component | Required design behaviour | States / accessibility |
| --- | --- | --- |
| Desktop workspace | Project context, object tree, viewport, conversation, inspector, scene/camera controls and history access. | Resizable/collapsible panels, visible active scene/camera, selection synchronisation and keyboard access. |
| Phone workspace | Conversation-first shell, full-screen viewport, scene/camera controls and contextual bottom sheets. | Touch orbit/zoom, no hover-only actions, preserve essential approve/review/compare functions. |
| Object inspector | Object identity, dimensions, protection state, source/proposed material and warnings. | Selected/highlighted/locked/ambiguous/unsupported states. |

## MODELLOCK-PRD-005 v1.3

### 2. Users and roles

- Architect/designer relying on accurate presentation
- Geometry/scene engineer
- QA engineer
- AI orchestration service

### A1. Outcome and UX specification additions

Turn the geometry promise into a fail-closed verification contract with repeatable evidence.

| Screen / surface | Required content and behaviour |
| --- | --- |
| Import fidelity result | Per-dimension pass/warning/fail/not-tested result and render eligibility. |
| Geometry protection panel | Strict Render mode, protected objects/camera, tolerance profile and scope. |
| Operation preflight | Proposed changes, protected properties affected, policy decision and blocked reasons. |
| Verification report | Import fidelity, geometry integrity, camera integrity and appearance QA shown separately. |
| Difference inspector | Object/property diff, tolerance applied, expected vs actual and exportable evidence. |

### C1. Feature-specific screen and interaction requirements

| Screen / component | Required design behaviour | States / accessibility |
| --- | --- | --- |
| Geometry status indicator | Import fidelity, geometry integrity, camera and appearance QA reported separately. | PASS/WARN/FAIL/PENDING with label, icon and expandable evidence. |
| Verification detail | Baseline, protected objects, tolerances/profile identifier, differences, limitations and decision. | Human-readable explanation and technical detail expansion. |

## MODELLOCK-PRD-006 v1.3

### 2. Users and roles

- Architect/designer using project assistant
- AI orchestration service
- Scene and permission services
- Human approver

### A1. Outcome and UX specification additions

Constrain AI to grounded understanding and typed proposals, with deterministic policy and execution.

| Screen / surface | Required content and behaviour |
| --- | --- |
| Conversation workspace | Active project/source/scene/camera/version context always visible. |
| Clarification card | Candidate objects, evidence, uncertainty and explicit user selection. |
| Operation plan review | Targets, property changes, before/after values, dependencies, scope, permission and warnings. |
| Approval/rejection state | Approve, edit, reject, stale and permission-denied states; approval binds to exact plan version. |
| Execution result | Deterministic execution status, resulting version, rollback action and originating plan link. |

### C1. Feature-specific screen and interaction requirements

| Screen / component | Required design behaviour | States / accessibility |
| --- | --- | --- |
| Conversation panel | Messages, attachments, current project context, streaming response and composer. | Thinking, retry, interrupted, offline, upload and clarification states. |
| Operation plan card | Target objects, proposed properties, effect, confidence, unchanged items and permission class. | Ambiguous target, blocked operation, edited, approved, rejected, stale and execution failed. |

## MODELLOCK-PRD-007 v1.3

### 2. Users and roles

- Architect/interior designer reviewing source look
- Visualiser selecting materials/lighting
- AI assistant recommending visual treatments
- QA reviewer

### A1. Outcome and UX specification additions

Ensure every visual enhancement is targeted, reversible, source-aware and quality-reviewed.

| Screen / surface | Required content and behaviour |
| --- | --- |
| Source appearance audit | Source material assignments, UV state, linked textures, light/environment inventory and missing channels. |
| Material/texture browser | Variant preview, channel availability, scale, colour space, mapping status and provenance. |
| Target confirmation | Highlighted object/surface IDs and correction before application. |
| Lighting setup | Source lights vs fixture geometry, proposed additions, environment and exposure controls. |
| Appearance QA | Cross-view consistency, unsupported channels, texture seams/scale and displacement warnings. |

### C1. Feature-specific screen and interaction requirements

| Screen / component | Required design behaviour | States / accessibility |
| --- | --- | --- |
| Material/texture panel | Source material, proposed variant, map channels, UV/scale warnings and preview. | Missing UV, missing texture, invalid map, approval and rollback. |
| Lighting panel | Source lights/environment, proposed rig/HDRI/exposure and affected views. | Preserved/source state, proposed change, warning and approval. |

## MODELLOCK-PRD-008 v1.3

### 2. Users and roles

- Architect/designer requesting preview/final
- Render operations administrator
- Rendering worker/adapter
- Scene services submitting render jobs

### A1. Outcome and UX specification additions

Define deterministic render-job states, output profiles, resource controls and measurable operational behaviour.

| Screen / surface | Required content and behaviour |
| --- | --- |
| Render setup | Scene version, camera, output profile, dimensions, format and cost/usage estimate where available. |
| Render queue | Job state, queue position if available, progress basis, started time and cancellation availability. |
| Render detail | Attempt history, worker/engine build, warnings, duration, GPU and failure code. |
| Preview review | Preview/final distinction, progressive update, render region and explicit regenerate action. |
| Failure/retry | Failure class, retryability, safe alternatives and preserved prior successful output. |

### C1. Feature-specific screen and interaction requirements

| Screen / component | Required design behaviour | States / accessibility |
| --- | --- | --- |
| Render configuration | Scene version, camera, profile, resolution, usage estimate and submit action. | Validation, insufficient entitlement, estimate unavailable and submit confirmation. |
| Queue/progress | Queue rank/state, progress when measurable, cancellation and retry. | Queued/preparing/rendering/verification/complete/failed/cancelled. |

## MODELLOCK-PRD-009 v1.3

### 2. Users and roles

- Architect/designer reviewing deliverables
- Visualiser managing camera views
- Project owner exporting images
- QA/support reviewing verification history

### A1. Outcome and UX specification additions

Maintain immutable provenance and safe restoration across project versions, renders and reports.

| Screen / surface | Required content and behaviour |
| --- | --- |
| Render gallery | Thumbnails, project/scene/camera/version, status, date and filters. |
| Render detail | Full lineage, profile, approvals, geometry/camera/appearance result and download actions. |
| Comparison | Side-by-side images plus metadata and independent verification status. |
| Restore confirmation | Selected prior state, impact, creation of a new version and confirmation. |
| Output delivery | Supported file format, resolution, metadata and report availability. |

### C1. Feature-specific screen and interaction requirements

| Screen / component | Required design behaviour | States / accessibility |
| --- | --- | --- |
| Render gallery | Preview image, project/version, camera, profile, created date and verification summary. | Loading, empty, failed, verifying, complete and deleted. |
| Verification report | Geometry, camera, appearance QA, evidence and limitations. | Readable summary with expandable technical detail. |
| Comparison / export | Original/current comparison, output metadata and download. | Expired link, permission denied, export failure and restore-as-new-version. |

## MODELLOCK-PRD-010 v1.3

### 2. Users and roles

- Individual customer/subscriber
- Account owner
- Billing/support administrator
- Entitlement and metering services

### A1. Outcome and UX specification additions

Separate pilot cost protection from payment processing and prevent duplicate or unexplained render charges.

| Screen / surface | Required content and behaviour |
| --- | --- |
| Plan and allowance | Current pilot/plan entitlement, available quota, included renders and limits; no payment setup assumed for complimentary pilot. |
| Pre-render estimate | Estimated usage/cost with estimate label, assumptions and confirmation. |
| Usage history | Job, tier, date, status, estimated/final usage and adjustment history. |
| Limit reached | Clear limit reason, reset/upgrade/support next step; no job submission. |
| Admin ledger adjustment | Append-only correction with reason, actor, source job and approval. |

### C1. Feature-specific screen and interaction requirements

| Screen / component | Required design behaviour | States / accessibility |
| --- | --- | --- |
| Usage dashboard | Plan/entitlement, render usage, allowance, cost/credit estimate and ledger. | Pilot entitlement, near limit, exhausted limit, estimate unavailable. |
| Payment/plan management | Plan details, terms, confirmation and payment status where enabled. | No-charge pilot state, payment pending/failed/cancelled and receipt. |

## MODELLOCK-PRD-011 v1.3

### 2. Users and roles

- Product/operations administrator
- Compatibility QA engineer
- Rendering operations engineer
- Customer support
- Product analyst

### A1. Outcome and UX specification additions

Provide operational oversight and privacy-safe measurement without turning internal controls into customer-facing scope.

| Screen / surface | Required content and behaviour |
| --- | --- |
| Operations dashboard | Import/render queue health, failures, latency and capacity; access only by internal authorised roles. |
| Job detail | Safe diagnostics, IDs, status, retry and permitted logs; customer content hidden by default. |
| Registry management | Test runs, review queue, stale records and publish controls. |
| Analytics workspace | Versioned funnel, import/geometry/render metrics and segmented pilot outcomes. |
| Feedback triage | Category, workflow link, status, owner and resolution; sensitive model/prompt content excluded unless explicitly authorised. |

### C1. Feature-specific screen and interaction requirements

| Screen / component | Required design behaviour | States / accessibility |
| --- | --- | --- |
| Registry admin | Test records, evidence, approval, publication and audit. | Role denial, private evidence, stale result and publish confirmation. |
| Operations dashboard | Import/render queue, status, diagnostics, event metrics and support record. | Data stale, partial telemetry, access denied and incident state. |

## MODELLOCK-PRD-012 v1.3

### 2. Users and roles

- Customer/project owner
- Internal support/operations
- Security/privacy owner
- External data processors

### A1. Outcome and UX specification additions

Make the confidentiality and lifecycle promises enforceable for models, derived scenes, conversations and renders.

| Screen / surface | Required content and behaviour |
| --- | --- |
| Privacy and consent settings | Data use purpose, optional training consent state, provider disclosure and revocation. |
| Data export/deletion request | Affected data categories, hold status, request progress and completion evidence. |
| Privileged access approval | Actor, purpose, resource scope, approver, expiry and audit. |
| Security incident console | Incident category/severity, affected service/data class, containment and status. |
| Vendor processing register | Provider, service purpose, data categories, region, retention, no-training/security terms and review status. |

### C1. Feature-specific screen and interaction requirements

| Screen / component | Required design behaviour | States / accessibility |
| --- | --- | --- |
| Consent and privacy settings | Purpose-specific AI training consent, current choice, date and revoke control. | Granted/denied/revoked/pending; no preselected consent. |
| Deletion/export flow | Scope, consequences, confirmation, hold status and completion. | Pending/held/failed/completed with clear explanation. |
