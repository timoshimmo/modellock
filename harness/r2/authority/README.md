# R2 · E09 row 10 · Private receipt recovery

**Decision remains HOLD.** This test isolates the local authority check between private staging and a diagnostic receipt. Delivery is always BLOCKED. No credential, live approval, payment service, publication endpoint or customer input was involved. Trace to RND-FR-008/012/013, GEO-FR-010/011, AI-FR-006/013 and VER-FR-009/010.

## Executed evidence

[trial.py](trial.py) replayed the [R1 bridge](../../remediation/bridge/README.md) across six historical synthetic observations. It compared each recorded request and reply to the retained capture, manifest and baseline, then reran the bridge checks against the original private files. The private run inserted the verified EXR bytes themselves into a SQLite database inside a fresh temporary directory per scenario. Only digests and outcomes are in [evidence.json](evidence.json). Repeating the private run produced byte-identical evidence. The directories are removed after testing.

The six renderer controls and eleven additional trials produced these outcomes.

| Scenario | Observation |
|---|---|
| Cycles plain and finish | One diagnostic receipt each. Duplicate callback rejected. |
| Cycles changed pose or lens, Mitsuba plain or finish | Zero receipts. A difference or absent base-colour check blocks acceptance. |
| Before staging, wrong bytes, swapped response or forged MATCH | Zero staged records and zero receipts. Tested with both captures and private EXRs. |
| Artifact drift or substituted reply | Zero receipts. Changed bytes or an unrelated matching response failed the binding check. |
| Revoke or expire | Zero receipts. Revocation persisted across connection changes. Expiry at logical tick 10 rejected the callback. |
| Supersede | The older attempt failed. Only the replacement acquired a receipt. |
| Controller restart | Epoch advanced before resuming callbacks. The pre-restart response failed twice. |
| Rollback | Revision 2 invalidated the earlier receipt without deleting it. No new receipt was issued. |
| Crash inside receipt transaction | A subprocess exited with code 72 after the insert and before commit. Reopening exposed zero receipts. Restart fenced both late callbacks. |

Twelve unit tests also challenged four concurrent connections submitting the same callback, with one insertion and three duplicates. They checked an expired lease followed by clock regression, replacement before expiry, revocation across restart, inactive scope and rollback before a late reply.

## Mechanism and replay

The board identified a defect in the initial trial. Supplying plain bytes alongside the finish request and reply produced a local receipt because staging trusted its input tuple. The corrected controller independently replays the retained R1 reference at initialization and pins the request, artifact kind, required digest and expected response digest before any staging request. Capture and EXR paths are distinct. The regression tests also change a failed lens result to MATCH while preserving its real binding.

Each database represents one historical request in an isolated scenario. A new attempt increments the durable fence. A ticket binds request digest, fence, simulated authority revision, expiry, artifact kind and both pinned digests. In one immediate write transaction the controller checks the live record, nondecreasing logical clock, fence, lease, staged bytes, bound reply and all three required dimensions. A uniqueness constraint limits local receipts to one per revision. A controller restart is an explicit fence advance before accepting callbacks. Restart cannot reactivate a revoked scope. Rollback advances the authority revision and disables the previous grant. The model does not restore scene data. R1 references the separate Lab 08 scene restore.

Run from the repository root. The first two commands use the retained R1 packet and stage capture bytes. Tests compare their authority outcomes to the retained EXR trial and check its expected EXR digests. Only the third command reopens the original private EXRs. The scratch location may disappear.

```sh
python -B -m unittest discover -s harness/r2/authority -v
python -B harness/r2/authority/trial.py
python -B harness/r2/authority/trial.py /tmp/r1render3 | cmp - harness/r2/authority/evidence.json
```

The local controller trusts the fixed R1 packet, logical time, event source and staging code. Its ticket is a deterministic correlation digest, never an authentication credential. The experiment cannot prove independent renderer attestation, cross-database replay resistance, authentication, signed revocation, clock consensus, crash recovery before a revocation intent is persisted, host failure or atomic publication across services. The crash test exercises process termination with local SQLite recovery. No physical power interruption was tested.

**Smallest next test.** Platform, Security and QA should use independently authenticated services and a synthetic private object store. Pause between staging and publication, revoke authority or replace the attempt on a separate controller, interrupt the first controller, then race delayed callbacks against recovery. Require zero readable stale objects, no duplicate receipt and an independently reconciled audit trail before reconsidering this gate.
