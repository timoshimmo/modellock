# Identity brief and provisional handoff

Master §9.3 and PRD-013 v1.1 §§2–10, 13–19 and A1–A7 govern. These are directions for review only. No visual identity, vendor, type licence for deployment, breakpoint or product claim has been approved.

## Identity system

Use MODELLOCK as the legible product name. Place “by Echiche” on a smaller secondary line or alongside the wordmark with breathing room. Use the endorsement on entry, onboarding, project covers and formal output. Compact navigation can use the symbol with an accessible product name when the full identity is established elsewhere. Do not compress the descriptor into a favicon.

| Study | Construction to refine | Typography and pairings to test | Failure to look for |
|---|---|---|---|
| Datum | Two opposed M uprights and a square datum below the opening | Tight sans display, mono evidence labels, cobalt on cool white and pale blue on navy | The point disappears or reads as an alert |
| Atelier | Nested arch and central mullion using a common baseline | Serif headlines, sans controls, russet on warm paper and peach on dark umber | Counters close at small size, editorial hierarchy obscures warnings |
| Aperture | Isometric aperture with three planes and negative space | Wide uppercase name, compact heavy headings, graphite and citron with deep green on light surfaces | Reads as a generic cube or the accent is interpreted as a successful check |

Only after selection, commission optical sizing and final paths. Supply primary and endorsed horizontal and stacked variants, app icon, symbol, positive, reversed, one-colour and monochrome masters. Derive clear space from the approved mark and set minimum sizes after testing favicon, app bar, report, email and print. Supply SVG masters and checked PNG exports at required densities. Include construction, clear space and contrast diagrams. Forbid stretching, rotation, unapproved effects, noisy backgrounds and use as a verification badge. Record ownership, clearance and export checksums.

## Writing and imagery

Lead with the affected object and the action. Put a limitation next to the choice it affects. Explain missing evidence and the safest next action. Avoid simulated certainty, anthropomorphic magic and blanket accuracy claims.

| Situation | Example copy |
|---|---|
| Proposal | “Change only the island front to smoked oak. Review the target before approval.” |
| Ambiguous target | “Two islands match. Select one in the object list.” |
| Stale approval | “The project changed on another device. Review the new revision.” |
| Missing camera | “This export did not include Camera 02. Choose an available view.” |
| Incomplete evidence | “Geometry check pending. No comparison report is available yet.” |
| Registry | “Choose an application, exporter and version to see tested routes and limitations.” |

Keep camera, lighting and composition fixed when comparing materials. Label the source, proposal, preview or final explicitly. Distinguish real customer work from illustrative studies and secure rights before publication. Pair every meaningful icon with visible context and an accessible name. Use consistent strokes, optical weight and distinct silhouettes for lock, pending, warning and failure. Keep status labels separate from the brand accent. Reports and emails need plain-text outcomes and a route back to the authorised record.

## Provenance and licensing

The two illustrative stills were generated locally for this review with a procedural Blender 4.3.2 scene, authored meshes, materials and lighting. The kitchen uses the same camera and changes the island front material. No customer model, texture library, stock image or paid renderer was used. Treat these as concept imagery. The three inline SVG studies are original geometric sketches, with no trademark or distinctiveness clearance.

The prototype requests locally installed sans, serif and mono families with fallbacks. No web fonts are downloaded or redistributed. PDF subset inspection identified Liberation Sans and Serif (SIL OFL 1.1) and DejaVu Sans Mono (Bitstream Vera licence with DejaVu changes in the public domain), checked against the installed package notices. See [Liberation](https://github.com/liberationfonts/liberation-fonts) and [DejaVu](https://dejavu-fonts.github.io/License.html). Before production verify vendor, version, distribution and embedding rights, fallback metrics, language coverage, weight availability and browser performance. Replace any unlicensed asset. No concept implies exclusive rights.

## Developer handoff boundary

The [JSON study](prototype/concept-tokens.json) supplies shared scale values and three pairs of theme maps. The [CSS export](prototype/concept-tokens.css) replaces dots with hyphens and prefixes names with two dashes. Scope each map by data-brand and data-theme. Study-specific swatches represent example materials. The prototype CSS still contains optical adjustments and sizes for exploration. Do not import it into production.

After sign-off, publish a versioned approved token source, aliases for layout and component states, CSS and machine-readable exports, documented exceptions, asset inventory, licence notices and change log. Validate type scale and wrapping, focus, theme persistence, forced colours, reduced motion and all semantic pairs. Capture each screen with actual components and state transitions at agreed breakpoints. Test keyboard, touch, assistive technology and 3D alternatives. Attach usability results, diffs and named approvals before promoting a regression reference. Pin the prior release and restore its complete asset and token set on regression. Keep status values consistent with Master A13.2 across assistive, viewport and report representations.
