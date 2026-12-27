# MODELLOCK by Echiche · Founder review

**Prompt 04 · Concept study 0.1 · 27 December 2026.** Awaiting Founder and Product review. All imagery, symbols, type choices, colours and layouts are exploratory.

[Open the eight-page visual review](founder-review.pdf) · [Record a decision](founder-decision.md) · [Compare device captures](studies/)

## One decision, three readings

A designer wants to replace ash with smoked oak on the kitchen island front. The camera stays locked. The user can inspect the proposal, but approval is unavailable while checks are pending. Compare which design communicates those facts best. The scene is synthetic. The images illustrate a proposal and carry no geometry, compatibility or rendering assurance.

### A · Datum

A blue reference mark, compact sans-serif labels and ruled rows put the revision, decision and evidence together. Test whether the small blue target competes with the primary action.

![Datum laptop study with the kitchen on the left and a technical change summary on the right](studies/datum-desk.jpg)

### B · Atelier

A nested arch, warm paper tones and a serif heading give the finish change the prominence of a sample in a material library. Test whether the longer reading path still works in a dense compatibility table.

![Atelier laptop study with an editorial change summary on the left and the kitchen on the right](studies/atelier-desk.jpg)

### C · Aperture

An open cube, dark surround and inset comparison bar prioritise the camera view. Test whether the citron action colour is mistaken for a successful check and whether the dark surround changes perceived material colour.

![Aperture laptop study with a wide dark workspace and comparison controls on the image](studies/aperture-desk.jpg)

## Try the prototype

Open [prototype/index.html](prototype/index.html) from the downloaded folder, or run the command below at the repository root and open the local server on port 8414. The prototype needs no packages or credentials.

```sh
python3 -m http.server 8414 --bind 127.0.0.1 --directory docs/design/prototype
```

1. Switch Direction while staying on CHAT-002. Compare **Ash** with **Smoked oak**. Enlarge the sample and press Escape to return. Select the island marker or choose SCN-002 to inspect the text hierarchy.
2. Switch to the opposite theme. Use Screen to jump to any of the 19 A1 surfaces. State previews ten alternate messages per screen. The controls simulate individual situations, not a connected login, import or approval service.
3. Walk FILE-001 → FILE-002 → SCN-001 → SCN-002 → CHAT-001 → CHAT-002 → MAT-001 → RND-001 → VER-001. Links move between studies. The sample blocked import cannot create a real baseline. Review the four separate pending results.
4. Repeat at a narrow width. Compare REG-001 with the restricted REG-002 and OPS-001 studies. Internal views are present only for design review. No credentials, files, payments, analytics, model calls or network APIs are used.

For a repeatable review use query parameters such as `?direction=Atelier&theme=dark&screen=CHAT-002&state=blocked`. Valid directions are Datum, Atelier and Aperture. State selection changes the message, not the project. The nine captures hide review controls to show the concept alone.

## Review materials

| Question | Reference |
|---|---|
| Which choices require sign-off? | [Founder record](founder-decision.md) and [identity brief](identity-and-handoff.md) |
| Where is each screen and state defined? | [Screen register](screens.csv), [component register](components.csv) and [interaction guide](component-guide.md) |
| Which tests apply? | [Requirement links](traceability.csv), [accessibility and device plan](accessibility-and-qa.md) |
| What has actually been tested? | [Review evidence](../../harness/code_review/prompt-04.md) and [usability protocol](usability-study.md) |
| What can engineering inspect? | [Study tokens](prototype/concept-tokens.json), [CSS export](prototype/concept-tokens.css) and [handoff conditions](identity-and-handoff.md) |

The studies use a shared review shell. They are not final screen designs, a functioning 3D viewer or a production component library. PRD-013 A5 through A7 and the [design gate](../governance/release-gates.md) still apply.
