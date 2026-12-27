# Stage 0 lab and evidence protocol

**Design only.** Apply ADR-001, ADR-004, ADR-011, ADR-012 and ADR-013 as proposals. Start with local synthetic work. A container command, an installed parser or a successful render does not establish an approved isolation boundary.

## Lanes and prerequisites

| Lane | Preparation | Allowed movement |
|---|---|---|
| Authoring | Licensed workstations for the exact source builds. Use synthetic reference dimensions and an independently recorded object, material and camera inventory. | Export through an authorised operator. Transfer by approved private channel with rights record and digests. Never share login details or licence keys. |
| Quarantine | Restricted immutable generation, random project-scoped identifier, deny execution, no public URLs. Check access, rights, content length and server-computed digest before opening. | A broker issues scoped read access to one job only. No customer files or third-party scanning service. |
| Inspection and parsing | Separate ephemeral workers and identities for inspection and format translation. A security reviewer must verify isolation before ingestion. | Immutable input, bounded temporary working area, private candidate output. No publishing, registry writes, external requests or shared host mounts. |
| Admission and QA | Independent process validates candidate size, schema, finite quantities, references, losses and profile binding. Separate verifier sees pinned copies of expected and actual data. | Only the authorised coordinator can promote a candidate. No parser, renderer or verifier can change its own test oracle. |
| Rendering | Disposable local CPU runs on admitted synthetic scenes first. Separate GPU pool only after the written trial gate. | Export only allowlisted dependencies. Capture evaluated scene and output together. Workers cannot issue download grants or publish a compatibility result. |

**Capacity snapshot, 27 December 2026.** The current Linux task reports a quota equivalent to four CPUs and a 32 GiB memory limit. No NVIDIA or DRI device was visible. Blender 4.3.2 is present. Host Python did not resolve ifcopenshell, bonsai, fbx, pxr or pyluxcore. Neither a reviewed sandbox nor an approved provider is evidenced. Recheck image, architecture, package builds and device exposure at every run. No entitlement follows from local availability.

## E02 · Containment before content

1. Security reviews a disposable VM or equivalently isolated worker image, digest, native dependencies, scanner and signature freshness. Use an unprivileged account, read-only system, no privileges or host control sockets, no process inheritance of credentials, restricted system calls, no inbound access and denied network egress including DNS and metadata endpoints. Keep GPU and parser workers separate.
2. Record hard limits **before dispatch** for request and part bytes, entry count, path length, nesting, expansion ratio, total expanded bytes, asset dimensions, decoded pixels, mesh complexity, CPU time, wall time, resident memory, scratch and output bytes, process count, open files, log volume and retries. A missing limit blocks the run. Use a supervisor outside the worker to enforce quotas and stop the entire job on violation. Select lab caps below measured host headroom. Production caps require separate approval.
3. Prove containment first with inert synthetic controls and a mock broker. For each limit test a permitted case, boundary and a bounded over-limit declaration. Use simulated exhaustion rather than dangerous payloads. Check permission denial, cancellation and worker cleanup. Retain supervisor observations, not merely worker statements.
4. Pin the received generation and compare signature, MIME, format and supported variant. Verify every asset against its manifest. Reject unsafe paths, ambiguous case or Unicode collisions, links, absolute paths and escapes. Reject opaque archives that cannot be screened. Bound expansion while streaming. Do not fetch remote references. Treat embedded text and scripts as data. Require a fresh worker after inspection.
5. On denial, unexpected network activity, resource breach, scanner uncertainty or crash, stop, revoke grants, quarantine output and retain a redacted reason. Preserve the original under its rights policy. Require security review before retrying containment failures. Retry only classified transient faults within budget, with a linked attempt and no duplicate promotion.

**Exit evidence:** image manifest, reviewed cap profile, supervisor logs, denied-access observations, cleanup report and a witnessed repeat. Any escape, unauthorized access or privileged write stops the lane. No security test was executed during planning.

## E03 · Admission experiment

For each screened route first compare the authoring inventory to the export, then the export to the adapter candidate. Record unsupported, lost and unknown separately. A conversion step needs its own manifest. Use two fresh imports of identical bytes as a starting repeatability check. Compare entity correspondence, units, transform order, hierarchy, variants, cameras, material slots, UVs, lights and unresolved dependencies. Change one factor at a time. Mask only reviewed incidental run metadata when comparing logical records.

| Condition to exercise | Proposed lab response, pending ML-A10-02 |
|---|---|
| Screening failed, unsupported schema, no trustworthy unit basis or invalid critical identity | BLOCKED. Quarantine or request a new export. No trusted baseline. |
| Bounded inspection safe but protected membership uncertain | PREVIEW_ONLY only with a recorded permission for inspection. Show losses, prevent final output. |
| Known non-critical loss with explicit permission for limited rendering | RENDERABLE_UNVERIFIED only under an approved downgrade rule. Keep the warning with every derivative. |
| Complete evidence and approved route-specific eligibility checks | RENDERABLE_VERIFIED is eligible for subsequent verification. A render still needs its own checks. |
| Missing policy, conflicting evidence or undefined case | Hold promotion. Record the unknown and refer to Interoperability and QA. Never infer verified eligibility. |

These are proposed test expectations. Until the matrix is approved, retain candidates as isolated lab inputs only. Missing texture, missing camera and lost geometry each get separate experiments. Do not silently substitute a camera, fabricate a material or infer geometry quality from appearance. Invalidate stale claims on build, route, profile or policy change.

## Evidence storage and custody

Use the [run template](run-record.md) for each experiment attempt. Proposed logical path inside a **restricted evidence store**, outside the checkout:

```text
stage-0/<campaign>/<experiment>/<fixture-instance>/<run-id>/
  run.md
  manifest.json
  environment/
  observations/
  comparisons/
  review/
```

The lab custodian must designate a location, owner, approved region, encryption, access groups, retention deadline, hold rules and deletion process first. An isolated local directory with the same controls may hold synthetic runs. Never commit raw source files, asset bundles, confidential output, object URLs or credentials. Git may contain approved redacted indexes and references only. A public source still needs permission for the intended use.

- Allocate a unique run ID before starting. Store the rights-cleared intake record (E02 precedes scene admission), input and dependency digests, ground truth and pinned profile references. Record tool versions, revision, hardware, invocation without secrets and UTC timestamps. Separate source declarations from observed facts.
- Hash every retained file with SHA-256 and record relative path, byte count, media type and classification in the manifest. Seal the manifest digest in the independent run index. Append signed review records referencing that digest. Never rewrite an original run to add a retest. Restrict raw evidence by project and role, audit reads and redact filenames and model content from telemetry.
- QA verifies rights, completeness, hashes and reproducibility from a clean environment. Record discrepancies and link defects, reruns, withdrawals and superseded records. A failed attempt remains in the denominator. On rights expiry, stop reuse and follow approved retention, backup and deletion rules. Retain only authorised minimal audit metadata.
- Registry reviewers receive redacted evidence for the exact application/exporter/adapter/profile tuple. Publication requires separate approval and expiry controls. No public listing follows from this programme.
