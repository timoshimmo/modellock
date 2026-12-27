# Component and screen handoff guide

**Provisional design references only.** Source is MODELLOCK-PRD-013 v1.1 in [product source](../product-source/MODELLOCK-PRD-013_v1.1.docx). These specifications support prototype review. The Founder has not approved a direction here. No production library, values, assets, viewport matrix or accessibility standard is selected.

## Reading the registers

- [Screens](screens.csv) preserves the 19 A1 IDs and nine §4.5 applications. SURF-01 through SURF-09 identify brand contexts in source order. They overlap screens and do not imply nine additional product routes. Preserve the source scope, especially marketing, presentations and paid features. §6.1 hierarchy and interaction text is verbatim where linked. The choice of related core screen is provisional. Blank core fields mean no direct §6.1 counterpart.
- [Components](components.csv) assigns CMP-01 through CMP-13 in §8 order. Keep identifiers stable across revisions. The source variants and behaviour govern each family. Anatomy, token references, actions and adaptive patterns are proposals. On static surfaces a component indicates a comparable visual or content pattern, without implying interactive controls.
- [Traceability](traceability.csv) preserves §9 and §11 requirements and all 31 A2 links. §9 gives no explicit priority. Screen and component links indicate proposed review coverage. Intersect each requirement’s candidate families with those used on the selected screen. Screen and family QA lists are the union of related A2 tests. A test remains subject to its actual scope and fixture. No result is implied.

## Interaction contract for prototype review

| State | User feedback and recovery |
|---|---|
| Default, hover, focus, active, selected | Keep the accessible name stable. Show keyboard focus separately from selection. Make hover disclosures available on focus and tap. |
| Empty, loading, progress | Explain the first safe action. Label busy regions, expose measurable progress when available and announce milestones without stealing focus. |
| Disabled, read-only, blocked | State the cause and prerequisite next to the control. Preserve readable values. Do not allow an unavailable action through keyboard or touch. |
| Warning, error, offline | Keep reasons visible, associate validation with fields and retain safe draft input. Recheck authoritative state on reconnect before resubmitting. Never queue approvals silently. |
| Approval, pending, destructive | Identify exact target, revision, effects and cost when relevant. Keep a safe exit. Show a pending decision separately from execution. Invalidate stale approvals and require fresh review. |
| Success, recovery | Announce confirmed outcomes, expose evidence and give a named next action. Resume only after reconciliation. Restore as a new version where applicable. |

Apply Master A13.2 exactly. A §8 shorthand such as WARN needs a reviewed mapping to the relevant state family. Keep import eligibility separate from verification. Display import fidelity, geometry, camera and appearance independently. Missing evidence never implies PASS. Preserve text and icons in grayscale and both themes.

On phone prioritize conversation, a full-screen viewport and a single dismissible detail sheet. On tablet use adjacent panels when the task fits and collapse secondary detail first. On laptop retain flexible panes. Preserve project, selection, unsent text, decision state and job identity across resizing and theme changes. Maintain meaningful focus order and prevent horizontal page overflow. Offer labelled list or row views for intentional canvases and dense tables.

For CMP-10, pair the viewport with a keyboard-accessible object tree and property list. Expose names, hierarchy, selected IDs, transforms and locks. Provide named view choices and single-action controls alongside gestures. Preserve locked cameras. Communicate selection changes in text and expose equivalent inspection and status tasks outside the canvas. Record any unsupported interaction and alternative before acceptance.

## Handoff and review

For each screen record an annotated layout, interaction order, states and recovery, linked families, token version, supported devices and accessibility notes. For each family document measured dimensions, spacing, target area, keyboard behaviour, focus, announcements, responsive variants and examples. Resolve §7 semantic roles in both themes only from approved exports. Require contrast evidence, reduced-motion review, asset rights and a change log. Track exceptions by owner, affected IDs, rationale, approval and expiry.

Feature PM and Design Director review screen specifications under §14. Follow A4–A7 and the [approval matrix](../governance/approval-matrix.md) for independent QA, brand selection and engineering handoff. Record each run against build, device, viewport, input method, theme, test ID, expected and observed results, evidence, reviewer and disposition. Only reviewed differences can update approved baselines.

## Source QA catalogue

The following §18 and A3 definitions are unexecuted. The extra A3 scenario labels are preserved.

| Test | Scenario | Setup / action | Expected result |
|---|---|---|---|
| BDS-QA-001 |  | Render critical screens in light and dark theme. | All semantic tokens map correctly; no hard-coded theme leakage; text and controls remain legible. |
| BDS-QA-002 |  | Inspect geometry PASS/WARN/FAIL and compatibility statuses in grayscale. | Meaning remains clear through text, icon or shape; colour is supplementary only. |
| BDS-QA-003 |  | Keyboard navigate login, workspace, approval dialog, registry and render history. | All essential actions reachable; focus visible and ordered; dialog focus is managed. |
| BDS-QA-004 |  | Complete upload-to-render review on phone and laptop. | Same project state and essential actions are available; layouts adapt appropriately. |
| BDS-QA-005 |  | Trigger empty, loading, error, disabled, success and pending states for shared components. | Each state matches component specification and is understandable to assistive technology. |
| BDS-QA-006 |  | Change a design token in a controlled branch. | Affected screens/components are identified and visual regression review is required before release. |
| BDS-QA-007 |  | Inspect logo on light/dark surfaces, small favicon and app icon sizes. | Correct approved lockup/variant is used and remains legible. |
| BDS-QA-008 |  | Review product marketing and in-app accuracy statements. | No unsupported geometry guarantee, importer coverage or performance claim is present. |
| BDS-QA-009 |  | Check focus, contrast, form errors and status announcement. | No critical accessibility issue remains unresolved on primary paths. |
| BDS-QA-010 |  | Attempt to use an unapproved colour/font/component outside the token system. | Design lint/review flags the exception; approved exception is documented or the change is rejected. |
| BDS-QA-011 | Screen specification completeness | Audit every screen in A1 for user goal, layout, components, actions, states, responsive behaviour, accessibility and linked FR/QA IDs. | Every in-scope screen is complete or has an approved documented deferral; no Must interaction is left to interpretation. |
| BDS-QA-012 | Developer handoff integrity | Consume the approved token JSON/CSS exports and asset manifest in a clean client build. | Token names/values resolve; asset variants and component references match the approved design-system version. |
| BDS-QA-013 | Responsive task test | Run upload, import-audit review, object inspection, plan approval, render monitoring and result review across the approved phone/tablet/laptop matrix. | Critical tasks are achievable; context and state persist; all blockers are documented and assigned. |
| BDS-QA-014 | Visual regression approval | Compare supported screens across themes/viewports before and after token/component release. | Material diffs are reviewed; accepted diffs are baselined with decision, owner and affected screens. |
