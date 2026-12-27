# Prompt 04 design review · 27 December 2026

**Decision pending.** Baseline 2d25015. Scope is the [exploration package](../../docs/design/README.md). No approved identity, user study results, product test passes or production references are recorded. Prototype review used local tools and synthetic inputs only.

## Checks performed

| Evidence | Outcome |
|---|---|
| Python CSV and DOCX table comparison | 19 A1 screen IDs in order, nine §4.5 surface references, 13 component families, 20 FR rows and 31 distinct FR–QA links covering 14 test IDs. Screen and component assignments are proposed. |
| Node syntax checks on screens.js and study.js | Both passed. All 38 primary and secondary navigation destinations resolve. |
| Playwright, Chromium 156.0.8078.79 on Linux | 19 screens × three directions × two themes × six widths = 684 combinations. No horizontal document overflow in the default and recovery views tested. Verified each alternate state message appears. |
| Interaction smoke checks | 38 primary and secondary paths on the 360 px fixture. Ash and smoked oak selection, enlarged view, Escape focus return and state retention on theme switch passed. Operations, privacy, registry and billing studies hide the project image. |
| Colour calculation | Twelve text pairings per theme and direction. Lowest contrast was 6.09 to 1 for tested combinations. This does not test every hover, image, non-text or focus boundary. |
| Repeat capture | All nine CHAT-002 JPEGs matched byte for byte across two local runs. No production baseline approval. |
| Founder PDF | Eight pages. Rasterised and reviewed at contact-sheet size. Checked embedded font names with pdffonts. |

For reproduction serve the prototype locally as in the [index](../../docs/design/README.md). Use viewport fixtures 320×700, 360×800, 390×844, 768×1024, 1024×768 and 1440×900 at device scale 1. Exercise all selectors, check document width against the viewport, and verify the live message against screens.js. Contrast compares primary, secondary and accent text against canvas and default surface, primary text on selection, on-accent text on accent, and the four status foregrounds on default surface.

## Candidate reference procedure

Use CHAT-002 with state default, proposed smoked oak and fonts ready. Hide only the prototype review bar. Capture the full scrolling page as JPEG quality 89. Desk uses 1440×900 and tablet 768×1024 in the default direction theme. Phone uses 390×844 in the alternate theme. Datum and Atelier start light, Aperture dark. Keep old captures for comparison. Byte equality here only demonstrates local repeatability under the same browser and fonts.

## Limits and follow-up

The prototype changes example messages without executing account, upload, approval or rendering workflows. The 3D view is a still with an enlargement and object description. It cannot establish spatial interaction support. Tablet and phone studies are simulated viewports. No live devices, assistive technology sessions, trained participant sample, final asset clearance, production components or complete visual diffs for all states were tested. Review [the device plan](../../docs/design/accessibility-and-qa.md) and [usability study](../../docs/design/usability-study.md) before signing.

Keep AUD-H-08 through AUD-H-11, AUD-M-05, AUD-M-09, ML-A10-09 and ML-A10-10 under review. A design direction selection is only one decision. Confirm the A5 records and independently assess every PRD-013 A6 handoff condition before production use.
