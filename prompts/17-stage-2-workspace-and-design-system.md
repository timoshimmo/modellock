# Prompt 17 — Stage 2: Production Workspace, Responsive UX and Approved Design System

Act as Chief Product Design Director, Principal Frontend Engineer, Web 3D Engineer and Accessibility QA Lead.

## Entry conditions
Approved PRD-013 design direction, logo/brand assets, token values, component library, screen prototypes, responsive device/browser matrix and accessibility baseline are available. If not, continue only with reversible prototypes and clearly mark production UI blocked.

## Implement the feature surfaces
- Authentication, onboarding and project navigation.
- Upload/progress/retry and import audit.
- 3D viewport, orbit/zoom, object selection, hierarchy, camera/scene switching.
- Contextual inspector with object name/class, dimensions, protection state, source/proposed material, light/camera details and warnings.
- Conversation panel, clarification prompts, operation plan and approval cards.
- Material/lighting editor for the approved controlled subset.
- Preview/final render status and queue.
- Render gallery, version history, comparison and restoration as a new version.
- Geometry/camera/appearance verification report.
- Compatibility directory and internal registry views.
- Account, settings, theme and privacy surfaces.

## Design requirements
1. Use PRD-013 tokens and reusable components; no unapproved one-off colour/font/spacing values.
2. Support approved light/dark themes and persist preference.
3. Implement laptop multi-panel workspace and phone conversation-first workflow; preserve essential task parity, not just notifications.
4. Include loading, empty, selected, disabled, warning, blocked, failed, pending, success and recovery states.
5. Provide accessible keyboard and screen-reader alternatives for 3D tasks, and touch-friendly controls on phone.
6. Use stable screen/component IDs and map each screen to PRD requirement and QA test.
7. Avoid overly crowded panels; the viewport must remain usable at supported sizes.
8. Add visual regression baselines only after the design approver signs off.

## Validation
Run responsive tests on the approved browser/device matrix, keyboard/focus tests, contrast/status semantics, screen-reader checks and task-based usability tests. Record all visual exceptions as approved design-system exceptions. Do not claim accessible or responsive by visual inspection alone.
