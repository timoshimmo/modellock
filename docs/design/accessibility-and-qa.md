# Accessibility and design QA decision sheet

**Proposed • no signatures • release blocked.** PRD-013 v1.1 §§9–10, 13, 18 and A1–A4 govern this plan. See [approval authorities](../governance/approval-matrix.md) and [blockers](../governance/blocker-register.csv) AUD-H-10, AUD-H-11, ML-A10-09 and ML-A10-10. All A1 surfaces need review. Decisions BDS-OD-004 and BDS-OD-006 remain open. This sheet establishes no browser support, conformance result or production reference image.

## Proposed test matrix

Use CSS pixels for the **content viewport**. The dimensions below are repeatable layout fixtures, independent of physical device resolution and production breakpoints. Pair each fixture with real-device testing. Log actual layout and visual viewport, pixel ratio, zoom, input, browser chrome, OS build, browser build and assistive technology version. Record any difference from the fixture. A resized desktop cannot prove mobile behaviour.

| Run | Candidate device and OS | Browser and assistive technology | CSS viewport fixtures | Input and stress case |
|---|---|---|---|---|
| P1 | iPhone SE, 3rd generation, iOS 18 | Safari 18 and VoiceOver | 375×667, 667×375 | Touch, short landscape with software keyboard |
| P2 | iPhone 15, iOS 26 | Safari 26 and VoiceOver | 393×852, 852×393 | Touch, safe areas and dynamic toolbar |
| P3 | Pixel 8, Android 16 | Chrome stable and TalkBack | 412×915, 915×412 | Touch, enlarged text, back gesture |
| T1 | iPad Air 11-inch, iPadOS 26 | Safari 26 and VoiceOver | 820×1180, 1180×820, split 600×820 | Touch, external keyboard and trackpad |
| T2 | Galaxy Tab S9, Android 15 | Chrome stable and TalkBack | 800×1280, 1280×800 | Touch, rotation and keyboard |
| L1 | Windows 11 laptop | Edge and Chrome stable, each with NVDA | 1280×720, 1366×768 | Keyboard only, mouse, forced colours |
| L2 | Windows 11 laptop | Firefox ESR and NVDA | 1440×900, 1280×720 | Keyboard, 400% page zoom at 1280 wide |
| L3 | MacBook Air, macOS 26 | Safari 26 and VoiceOver | 1440×900, 1280×800 | Keyboard navigation enabled, trackpad |

Freeze exact supported patch builds and stable/ESR versions in a dated manifest before approval. Confirm physical access and security support first. If unavailable, record BLOCKED and request a reviewed replacement. Never count an emulator as a physical pass. Requalify after OS, browser, AT or rendering-engine changes.

- Repeat in light and dark, including system preference changes, explicit choice and reload. Exercise both orientations, software keyboard, reduced motion and text resizing to 200%. At 320 CSS px equivalent width verify reflow without page-level horizontal scrolling. Intentional spatial canvases and wide tables need equivalent linear information and controls.
- Sweep 320, 360, 430, 540, 700, 768, 900, 1024, 1152 and 1536 CSS px. Once breakpoint tokens are approved, add each boundary at −1, exact and +1 CSS px and a midpoint in every interval. Check clipped labels, overlapping controls, focus obscured by sticky bars and hidden actions. Do not derive layout tokens from fixtures.
- Run the [task protocol](usability-study.md) on each row. Resume the same synthetic project across P1/L1, P3/L3 and T1/L2. Compare project, revision, conversation, selected view, approval state, attempt, history and report. A stale client must refresh and request new review before any changed plan executes.

## Essential interaction contract

These are proposed acceptance checks for SCN-001, SCN-002, MAT-001, CHAT-002, RND-001 and VER-001. Preserve the same commands and state in a phone bottom sheet, tablet panel and laptop inspector. Expose a labelled HTML alternative before the canvas even if graphics fail. Avoid capturing browser or screen-reader shortcuts.

| Task | Pointer and touch | Keyboard and nonvisual equivalent |
|---|---|---|
| Select an occurrence | Tap or click a hit target. Disambiguate overlaps in a named list. | Skip to searchable hierarchy. Up/down move, right expands, left collapses, Home/End navigate, Enter selects. Announce path, occurrence ID, selection count and protection. Offer plain list mode. |
| Inspect the scene | Open inspector from a selection. Keep a persistent path back to the model. | Read structured dimensions with units, source identity, location, parent, material slots, locked properties and missing facts. Mark unknown values explicitly. Selection, isolation and visibility leave source geometry untouched. |
| Navigate a view | Drag to orbit or pan and pinch to zoom. Provide single-tap step controls for each direction, fit and reset. | Tab to named buttons and activate with Enter or Space. Offer numeric view fields with units and textual position, orientation, framing and selected-object summary. Report unavailable modes and offer named views. |
| Change camera | Choose a saved view or request a new versioned camera. | Use a labelled select and confirmation. Read projection, lens, clipping, lock state and change summary. Distinguish temporary navigation from the locked render camera. Never overwrite the baseline. |
| Review a visual change | Tap an item to highlight exact targets. Compare current and proposed values. | Provide a text diff by occurrence and slot, exclusions, uncertainty and rollback path. Keep Reject and Edit reachable. Ambiguous targets block approval. Stale or changed plans require fresh review. |
| Review evidence | Open the report from queue or gallery, including after reconnect. | Read separate import fidelity, geometry, camera and appearance results with affected objects, reason, evidence availability and recovery. Provide text summaries for stills, comparisons and charts. A completed job alone proves no verification result. |

Never require hover, multi-finger gestures, dragging or a precise canvas hit. Propose 44×44 CSS px targets for critical controls. Audit WCAG 2.2 AA 2.5.8 at 24×24 CSS px minimum or documented applicable exception. A missing essential alternative blocks readiness. Record any unsupported interaction, limitation and independently tested substitute.

## Manual checks and evidence

1. Start at skip links and landmarks. Verify semantic names, roles, values, order and focus throughout AUTH-001, REG-001, workspace, approval and history. Tab exits the viewport. A modal opens on its title or safe first control, confines focus, closes safely with Escape and restores the trigger or logical successor. A nonmodal sheet permits return to the model. Never reset focus on a progress update.
2. Provide visible labels and instructions. Associate errors with fields, focus an error summary on failed submission and preserve valid entries. Announce meaningful upload, AI and render transitions once via a polite status region. Reserve immediate alerts for actionable failures. Reconnect from authoritative state without repeating approval.
3. Measure actual foreground/background combinations including overlays, focus and errors in each theme. Test normal text ≥4.5:1, large text ≥3:1 and meaningful graphics/control states ≥3:1 against adjacent colours where applicable. Confirm visible, unobscured focus. Use labels and shapes in grayscale and forced colours. Check reduced motion, flashing, captions and textual alternatives as applicable.
4. Combine automated inspection with manual testing of every applicable A and AA criterion across full processes. Record criterion, applicability, technique, expected and observed behaviour, evidence and reviewer. A clean automated report alone does not establish conformance.

## Regression and test ledger

All rows are **NOT_RUN** for release certification. Each row names the required artefact. See [source mappings](../requirements/requirement-test-links.csv) for the full PRD-013 A2 requirement links.

| Case | Evidence for review |
|---|---|
| BDS-QA-001 | Both theme captures, computed semantic pairings, persistence and absence of hard-coded leakage |
| BDS-QA-002 | Grayscale and contrast records for import, compatibility and verification labels, including warnings, pending and unavailable evidence |
| BDS-QA-003 | Keyboard and screen-reader task traces through login, registry, workspace, approval and history |
| BDS-QA-004 | Matrix overflow, focus, touch and context checks across upload through result, including intermediate widths |
| BDS-QA-005 | Shared component state captures and accessible name, role, value and announcements |
| BDS-QA-006 | Controlled token change, affected component/screen list and reviewed before/after diffs |
| BDS-QA-007 | Approved logo variants, background pairings, minimum sizes, favicon and app icon inspection |
| BDS-QA-008 | Claim review with route, accuracy and performance evidence for in-app and public copy |
| BDS-QA-009 | Contrast readings, error associations, focus order and state announcements with critical issues resolved |
| BDS-QA-010 | Negative lint test for unapproved style or component plus rejection or versioned exception record |
| BDS-QA-011 | All 19 A1 screen specifications checked for required fields, explicit deferrals and Must coverage |
| BDS-QA-012 | Clean client build resolving approved JSON, CSS, components, fonts, licences and asset manifest |
| BDS-QA-013 | Observed completion, cross-device continuity, recovery failures and named owners from task sessions |
| BDS-QA-014 | Signed visual diffs per affected screen, theme and viewport with old and new baseline IDs |

For each applicable screen and component, capture default, hover, focus, active, selected, disabled, empty, loading, pending, approval, progress, warning, blocked, offline, error, recovery and success. Document inapplicable combinations. Pin fixture hash, viewport, device scale, browser, build, approved token and font versions, locale, time and camera. Use a deterministic synthetic still behind viewport controls and separately inspect live 3D interaction. Mask only reviewed volatile regions. Never mask state labels, geometry warnings, focus or approval controls.

Keep concept captures for A Datum, B Atelier and C Aperture separate. Create immutable production baselines only after visual and accessibility approval. Compare every changed fixture against its matching reference. Route every unexplained difference to Design and QA. Record diff, reason, affected IDs, owner, decision and replacement version. Preserve old references and restore the prior approved set on regression. Pixel comparison cannot establish geometry integrity.

## Approval form

Proposed customer-facing baseline is [WCAG 2.2 Level AA](https://www.w3.org/TR/WCAG22/) subject to applicable law. Apply equivalent checks to internal tools as a proposal. QA Lead coordinates release evidence. Record named individuals, dates and decisions against a pinned version. Blank fields mean pending.

| Decision | Required review | Decision, named signers, date and evidence |
|---|---|---|
| Ratify WCAG 2.2 AA or document an alternative, legal scope and justification | Product + Engineering with Accessibility and applicable Legal review | Pending |
| Freeze device, OS, browser and AT builds, fixtures, breakpoint tests and release owner | Product + Design + Engineering with QA | Pending |
| Accept 3D alternatives, severity policy, manual audits and usability retests | Accessibility + Design + Product + QA | Pending |
| Approve concept and accessibility review before final palette or fonts | Founder | Pending |
| Authorise design gate and production handoff | Founder + Design Director + Product + QA, plus Technical Lead for handoff | Pending |

Proposed triage treats inaccessible critical actions, traps and misleading approvals or assurance as Critical. Major defects materially obstruct a task. Minor defects preserve task access. Record owner, impact, workaround, due date and independent retest. Hold release on unresolved Critical defects or missing required Must evidence. For eligible exceptions record scope, named authority, mitigation, expiry and retest. An exception does not establish WCAG conformance or override [release gates](../governance/release-gates.md).
