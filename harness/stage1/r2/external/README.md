# Private validation handoff • Stage 1 R2

**No dispatch.** The current [R6 blank response](../../r6/blank.json) binds the updated implementation. Recreate blank forms after a build change. The checker requires regular, single-link files and the two judges for E must differ from the owner, witness and each other. [R2 blank return](blank.json) records the prior build. A and B need independent records. C through F are waiting. No licences, scans, security boundary, dispatch rights, budget, provider or signature can be established by this tool.

## First handoff

On an approved Linux machine, check out the exact reviewed revision. Use Python 3.12 from the repository root. Set PRIVATE to a new directory under an existing restricted parent outside this checkout. Keep even the completed metadata out of Git, chat and CI logs. Do not include names, keys, project files or credentials. Use opaque references to controlled evidence.

```sh
umask 077
python -B -m harness.stage1.r2.external.readiness prepare "$PRIVATE"
python -B -m harness.stage1.r2.external.readiness check "$PRIVATE"
```

The first command creates 15 files and refuses reuse. The second returns 2 for incomplete evidence, 1 on an unsafe path and 0 only for a complete metadata rehearsal. The checker reads fixed JSON filenames, up to 64 KiB each. The CSV worksheets are for private human reconciliation only. It never reads filled worksheets, retrieves references or contacts a service. It always reports execution NOT_RUN and blocks intake and delivery. A machine result of REVIEW_ONLY requires independent verification of the actual records, scope and signatures.

| Step | Send to accountable reviewer through an approved private channel | Return condition |
|---|---|---|
| A | Revit operator, Licensing and QA | Follow [R6](../../../r6/revit/README.md). Complete R01-IFC.json and R01-FBX.json with the same authorised workstation and FX01/FX02 sources. Obtain a separate -review.json for each route. Each grant must cover its use, date and retention. Record any unavailable route separately under the [access rules](../../../../docs/stage-0/access.md). |
| B | Independent administrator, Security and Technical Lead | Independent disposable host required. Rehearse only approved synthetic controls. Use host.csv. Verify scanner build and currency, controller loss, two guests, aggregate peaks, denied network, sibling, write and malformed/oversize events, termination and cleanup. Enter positive integer CPU, byte and second limits. Keep B pending until witnessed. |
| C | BIM and Scene leads with independent Geometry QA | After A and B, reconcile operator.csv with author inventory, camera ambiguity, reference landmarks, materials, withheld oracle, repeat reader and loss report. No outside files may enter the room worker. |
| D | Geometry, Platform, Security and QA | After C, retain predeclared thresholds and error rates, separate authorities, revocation, stale worker and interruption trials. Trace every decision back to the protected inputs. |
| E | Rendering, SRE, Finance and two independent judges | After C and D, follow [R5](../../../../docs/stage-0/external-validation-r5.md) with signed budget.csv and attempt.csv. Before any separately authorised trial check the proposed batch in one currency's micro-units. Require cap greater than incurred plus committed plus worst case plus cleanup reserve. Return signed cancellation, billing, teardown and blinded comparison evidence. |
| F | Independent QA and Product with named authorities | After all prior returns, reproduce successful and denied cases, reconcile decisions.csv and escalate each unresolved exception for a human decision. |

## Return and stop rules

1. Use the manifest and build digest to identify this local implementation, original worksheets and validation tools. Attest the external host revision, scanner, platform and toolchain separately. An external build change needs a new review.
2. Fill B.json through F.json in order. Supply opaque lowercase identifiers of 3–80 characters with digits, hyphens and underscores allowed. Owner and witness must differ. Identify the signed record and the supporting records. Use UTC dates YYYY-MM-DD, with issue inclusive and expiry exclusive. Supply actual booleans and integer quantities. Preserve the generated field names. Keep referenced records immutable.
3. Run check after each return. Copy each required predecessor digest into the next form's parents map before obtaining signatures. A binds the build and both reviewed proposals. B–F each bind their own canonical JSON via [R6 digest](../../../r6/revit/preflight.py). A changed parent invalidates its dependent receipts. Reissue affected records. Never edit a signed generation in place.
4. Stop on missing proof, expiry, failed control, unexpected access, stale inputs, duplicate charge or a disputed claim. Preserve the private originals and negative results, fence the affected work and escalate to the named reviewer. Revoke access and verify teardown and deletion according to the approved retention schedule. The checker does not establish that a referenced trial passed, the evidence was signed or the people were independent. Human reviewers must verify these facts in controlled storage.
