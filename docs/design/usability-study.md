# Accessible workspace usability study

**Proposed protocol. No sessions conducted.** The observations below come from a source walkthrough at 2d25015. There are no participant findings, completion rates, approved visual choices or validated prototypes. BDS-FR-017, BDS-QA-004 and BDS-QA-013 remain unverified. Use the [device matrix and QA plan](accessibility-and-qa.md) for builds, inputs, release criteria and approval.

## Source walkthrough

| Documented observation | Hypothesis to investigate | Evidence needed |
|---|---|---|
| PRD-013 §9 requires phone conversation and sheets alongside laptop panels. Master §9.1 places model inspection beside conversation. | A sheet may conceal the selected object while a user checks an AI suggestion. | Observe whether participants can verify the occurrence, return to the proposal and keep context after rotation. |
| SCN-FR-005, SCN-FR-006 and GEO-FR-006 distinguish viewing from locked camera changes. | Temporary orbit may be mistaken for a saved render view. | Ask participants to identify the intended camera before submission and compare it with the recorded camera. |
| Master A13.2 and GEO-FR-010 separate job state and verification dimensions. | A completed still may be interpreted as proof despite missing evidence. | Ask what can be claimed about a mixed report without prompting the answer. |
| AI-FR-006 and AI-FR-013 bind approval to an exact plan and revision. | Returning on another device may make an obsolete proposal look actionable. | Observe recognition of the changed revision, refusal of stale approval and successful fresh review. |
| PRD-013 A4 requires accessible alternatives. BDS-OD-006 is open. | A visual selection alone cannot provide a reviewable target to everyone. | Compare named hierarchy and inspector tasks using assistive technology, touch and keyboard. |

These are candidate risks. The source walkthrough establishes neither usability defects nor user preferences.

## Proposed recruitment and controls

After approval, recruit 12 architectural or interior design practitioners for a formative round. Aim for six from each discipline, varied IFC/FBX experience and coverage of phone, tablet and laptop use. Include regular screen-reader users across desktop and mobile, low-vision users and keyboard or alternative-input users. Allow overlapping groups and participants’ own familiar input setups. Record gaps rather than inferring representativeness. This sample cannot validate market demand.

Obtain recruitment, privacy, accessibility accommodation and any spending approvals first. Explain withdrawal, note handling and the retention schedule. Seek separate recording consent. Use coded session IDs, isolated test accounts, fictional names and synthetic models. Do not collect client files, personal project details or credentials. Offer breaks, accessible instructions and an unrecorded option. Stop on distress, unintended disclosure or a real external action.

## Session guide

Allow approximately 60 minutes with optional breaks. Start with a device and input check. Show A Datum, B Atelier and C Aperture with equivalent copy, task, scale and content. Rotate all six presentation orders twice across the proposed sample. Ask what each communicates, which information stands out, what appears trustworthy and what still needs proof. Collect rationale before preference. Keep qualitative responses separate from Founder selection.

Use an approved interactive study build for behavioural tasks. Mark unsupported interactions NOT_RUN. Label simulations clearly. Alternate phone-first and laptop-first starts and include tablet handoffs. Assign each matrix row to a session or a separate QA run and distinguish participant evidence from engineering checks. Do not simulate assistive technology use on behalf of participants.

| Scenario and neutral prompt | Screens | Observable completion and recovery |
|---|---|---|
| 1. “Find out whether this export route has evidence for your exact version.” | REG-001, PROJ-001 | Identifies build, limitations and stale or unavailable record without assuming support. |
| 2. “Bring this sample into the project and decide what you can do next.” | FILE-001, FILE-002 | Resumes interrupted upload, identifies missing companion and distinguishes blocked versus permitted next actions. Supply a separately eligible fixture for later tasks. |
| 3. “Find the east lobby door, describe its finish and show which view will render.” | SCN-001, SCN-002, MAT-001 | Distinguishes duplicated labels by occurrence and path, checks material slot and named camera, restores view without changing geometry. Repeat through a non-canvas route. |
| 4. “Change only this finish. Check what would change before proceeding.” | CHAT-001, CHAT-002 | Clarifies ambiguous targets, rejects overbroad changes and approves only an exact scoped proposal. Change revision during device handoff and observe stale-plan recovery. |
| 5. “Continue on the other device and find out what happened to the render.” | PROJ-001, RND-001 | Finds the same project, version, approval and attempt after simulated disconnection. Avoids duplicate submission. |
| 6. “Which result would you share, and what could you say about it?” | HIST-001, VER-001 | Finds lineage and explains import, geometry, camera and appearance separately. Distinguishes a missing check from a pass. No real sharing. |

Use equivalent variants to avoid repeating answers. Cover both themes and avoid tying any direction to one theme or device. Ask “What do you expect next?” before revealing recovery guidance. Log any facilitator intervention. Collect perceived ease, confidence and rationale after each task. End by asking what was unclear, what participants would check independently and which critical workarounds they needed.

## Evidence and review

For each task log session code, task and fixture IDs, build, direction, order, device, browser, input, theme, expected state, observed state, elapsed time excluding breaks, errors, assistance, lost context and recovery. Classify as completed unaided, completed with help, unsuccessful, blocked or not attempted. Distinguish observed behaviour, self-report and reviewer interpretation. Store only authorised redacted evidence.

Report counts and denominators per task, input and device. Separate unassisted completion from assisted outcomes. List exclusions and missing coverage. Treat time and confidence as descriptive measures. A participant reporting trust does not validate an assurance claim. Do not set a success threshold retrospectively.

For every issue record screen, requirement, QA case, impact, reproduction, assigned owner, mitigation, due date, retest build and independent disposition. Escalate wrong-target approval, false verification interpretation or inaccessible essential tasks immediately. Design and QA review the evidence with Product and Accessibility. Repeat affected tasks after fixes. Approval remains blocked while critical defects, missing Must evidence or unapproved matrix decisions remain.
