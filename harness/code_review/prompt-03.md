# Architecture review · 27 December 2026

Baseline cdd9592. [Fourteen proposals](../../docs/architecture/README.md) are ready for technical review. This is a documentation checkpoint. Product tests and technology trials remain NOT_RUN.

## Independent review and integration

Platform and workspace review covered command ownership, stores and wire compatibility.
The BIM and geometry review covered fidelity, identity, scene resolution and evidence.
Rendering and SRE review covered appearance conversion, capacity, telemetry and usage.
The lead integrated these with permissions, ingestion, AI and the shared contract boundary.

| Cross-review finding | Change made | Future negative check |
|---|---|---|
| Registry review and publication appeared to be one privilege | Separate actors in the context view and explicit recorded review in ADR-001 | Reject tester self-publication and stale evidence |
| A render lease might expire while verification was running | ADR-010 ends the render lease at private intake. A separate verifier lease and publication fence protect the same immutable attempt. | Cancel while verification runs, replay the old lease and swap the artifact digest. No publication or duplicate debit. |
| Unavailable verification had no bounded terminal path | ADR-008 and ADR-010 distinguish a new verification run from a new render attempt. The sequence withholds delivery and reconciles the allowance. | Exhaust verification retries. Preserve missing evidence without fabricating a geometry failure or PASS. |

## Documentation checks

- Python 3 checked 14 numbered files for the five metadata fields, Proposed status, nine populated template sections and index entries. All passed.
- Compared 155 distinct literal FR, NFR, test and decision IDs with the requirement, test and decision registers. All 48 cited blocker IDs exist. Checked 37 local architecture links. These are reference checks, not proof of requirement implementation.
- Mermaid 11.12.2 with jsdom 26.1.0 in a temporary directory parsed five flowcharts and four sequence diagrams. Syntax passed. No visual browser check was performed. Python graphlib confirmed that all 14 decisions precede the integration milestone in a cycle-free graph.
- SHA-256 verification matched all 19 registered source files. No modifications to source documents or governance dispositions. Whitespace checked with `git diff --cached --check`.

## Remaining decisions

The [release gates](../../docs/governance/release-gates.md) and [approval matrix](../../docs/governance/approval-matrix.md) still apply. Each ADR lists its own evidence, reversal path and human approvers. Confirm authority and experimental scope before beginning trials. No adoption, provider rights, budget, customer data handling or external assurance claims are approved by this record.
