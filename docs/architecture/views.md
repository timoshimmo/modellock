# Mode A architecture views

Proposed for review at cdd9592. Read arrows as labelled calls or data movements. The diagrams describe responsibilities, not deployed infrastructure. See the [decision index](README.md) and [contract catalogue](contracts.md).

## System context

```mermaid
flowchart LR
  User["Project owner on phone or laptop"] -->|IFC or FBX package, intent, approval| ML["MODELLOCK"]
  ML -->|Import audit, still, lineage and report| User
  Visitor["Prospective user"] -->|Exact route lookup| Registry["Published compatibility view"]
  Tester["Compatibility tester"] -->|Fixture evidence| ML
  Reviewer["Independent reviewer"] -->|Record evidence review| ML
  Publisher["Registry publisher"] -->|Publish after review or withdraw| ML
  ML -->|Redacted approved records only| Registry
  Operator["Support and operations"] -->|Scoped case and job metadata| ML
  ML -->|Validate identity| Identity["Identity provider"]
  ML -->|Minimised context if authorised| Model["Model provider"]
  ML -->|Pinned render request| GPU["Cloud GPU capacity"]
  ML -->|Only if paid release approved| Pay["Payment processor"]
```

The customer directory must expose route limitations and freshness without exposing fixtures. An internal test record has no automatic publication path. Billing measures usage even in a complimentary pilot. Keep payment processing disabled pending OD-010.

## Containers and components

```mermaid
flowchart TB
  Browser["TypeScript workspace and public view"] --> Edge["Authenticated API and public read endpoints"]
  subgraph Control["One modular application"]
    Edge --> Auth["Identity, project access and policy"]
    Auth --> Import["Ingestion and registry"]
    Auth --> State["Scene versions and workspace"]
    Auth --> Plans["Grounding, proposals and approval"]
    Plans -->|Approved command only| Execute["Deterministic executor"]
    Execute --> State
    Auth --> Jobs["Admission, jobs and usage"]
    Auth --> Delivery["Release policy and delivery"]
    Auth --> Ops["Privacy, audit and operations"]
  end
  Control --> DB[("Relational state, outbox and leases")]
  DB --> Relay["Dispatch and recovery process"]
  Relay --> Parser["Sandboxed inspection and import"]
  Relay --> Render["Isolated cloud render worker"]
  Relay --> Verify["Independent verifier"]
  Parser -->|Candidate| Results["Authenticated result intake"]
  Render -->|Candidate| Results
  Verify -->|Evidence| Results
  Results --> Auth
  Control --> Store[("Private versioned objects")]
  Control --> Gateway["Purpose-limited provider gateway"]
```

A module owns its writes. The coordinator can call multiple module interfaces in one transaction. The relay only sees committed work. Large objects cross via task-scoped capabilities, never a queue payload. Separate worker pools allow different isolation and scaling without distributing transactional business logic.

## Trust boundaries

```mermaid
flowchart LR
  subgraph Public["Untrusted device and inputs"]
    Client["Browser, user text and files"]
  end
  subgraph Trusted["Project authority"]
    Policy["API, policy and grant issuer"]
    Check["Result admission"]
    Data[("Project metadata and private objects")]
    Policy --> Data
    Check -->|Recheck scope and lease| Policy
  end
  subgraph Isolated["Disposable execution environments"]
    Q["Quarantine"] --> Scan["Screening sandbox"]
    Parse["Separate adapter sandbox"]
    Worker["GPU worker"]
    V["Read-only verifier with evidence output"]
  end
  Client -->|Session and commands| Policy
  Client -->|Scoped part writes| Q
  Scan -->|Inspection result| Check
  Policy -->|Sealed input after screening| Parse
  Policy -->|Attempt-specific read set| Worker
  Policy -->|Pinned comparison inputs| V
  Parse --> Check
  Worker --> Check
  V --> Check
  Policy -->|Approved data subset| Outside["External processor"]
  Outside -->|Untrusted response| Check
```

The gateway applies purpose and region restrictions. Provider output is validated as untrusted data, and only leased worker results use a lease check. Neither a parser nor the model can approve or promote its own output. Use distinct identities and deny arbitrary egress. Keep operator access separate from project ownership.

## Data flow and lineage

```mermaid
flowchart TD
  Source["Sealed SourceArchive and asset manifest"] --> Run["ImportRun and route evidence"]
  Run --> Candidate["Canonical candidate and loss report"]
  Candidate --> Eligibility{"Approved import policy"}
  Eligibility -->|Unavailable or blocked| Stop["Diagnostics and remediation"]
  Eligibility -->|Preview only| Inspect["Restricted inspection"]
  Eligibility -->|Eligible under recorded policy| Base["Immutable scene and ProtectedBaseline"]
  Base --> Version["SceneVersion with approved overlays"]
  Plan["Plan digest and approval record"] --> Version
  Version --> Preflight["Independent scene check"]
  Preflight -->|Allowed by policy| Frozen["Frozen render request"]
  Frozen --> Art["Cloud still and evaluated input capture"]
  Art --> Report["VerificationRun and evidence"]
  Base --> Report
  Run --> Report
  Report --> Decision{"Delivery policy"}
  Decision -->|Allowed| Publish["Versioned gallery, still and report"]
  Decision -->|Missing or conflicting proof| Hold["Withhold and explain"]
```

A permitted unverified route retains its limitation through delivery. No diagram arrow upgrades eligibility. Product and QA must approve the handling of every downgrade, warning and incomplete comparison. Without that rule, hold the affected output.

## Upload and admission

```mermaid
sequenceDiagram
  actor U as Owner
  participant A as Project API
  participant S as Quarantine store
  participant W as Isolated workers
  participant V as Admission and verification
  U->>A: Start session with declared route and size
  A-->>U: Scoped parts, expiry and limits
  U->>S: Upload or resume acknowledged parts
  U->>A: Complete with digest and idempotency key
  A->>S: Seal exact generation and verify bytes
  A->>W: Screen package under resource limits
  alt Rejected, incomplete or inconsistent
    W-->>A: Diagnostics and retry classification
    A-->>U: Remediation without promotion
  else Screening accepted
    A->>W: Start fresh adapter task on sealed source
    W-->>V: Candidate, mappings and losses
    V->>A: Fidelity evidence and route policy inputs
    A->>A: Recheck scope and record eligibility
    A-->>U: Import audit and permitted next actions
  end
```

## Approve and execute

```mermaid
sequenceDiagram
  actor U as Owner
  participant A as Authorised project API
  participant M as Model adapter
  participant P as Policy and deterministic executor
  participant D as Transactional store
  U->>A: Describe intent on revision R
  A->>M: Bounded authorised facts
  M-->>A: Untrusted proposal and evidence references
  A->>P: Check schema, targets, protections and scope
  alt Missing evidence, ambiguity or denial
    P-->>U: Clarify or explain through API
  else Allowed proposal
    P-->>U: Display exact change and warnings through API
    U->>A: Explicit approval of plan version and digest
    A->>P: Recheck actor, revision, policy and expiry
    P->>D: Consume approval and conditionally append revision
    alt Stale or revoked
      D-->>A: No effects, refresh and request review
    else Committed
      D-->>A: Result, audit and outbox committed together
      A-->>U: New revision pending scene checks
    end
  end
```

## Render, verify and settle

```mermaid
sequenceDiagram
  actor U as Owner
  participant A as Jobs and usage
  participant W as Cloud worker
  participant V as Independent verifier
  participant D as Delivery
  U->>A: Submit pinned revision, view, estimate and key
  A->>A: Check eligibility, preflight and allowance
  A->>A: Commit reservation, attempt and outbox
  A->>W: Dispatch scoped lease after admission
  alt Cancelled or lease lost
    A->>A: Fence attempt and reconcile reservation
    W-->>A: Late candidate cannot publish
  else Worker completes
    W-->>A: Private output, evaluated input and digest
    A->>A: Check render lease, freeze candidate and release worker
    A->>V: Separate lease for attempt, revision and input and output digests
    V-->>A: Bound dimension evidence against baseline and overlays
    alt Required proof missing or policy fails
      A->>A: Keep pending within retry budget or fail and reconcile
      A-->>U: Withhold delivery and explain recovery
    else Delivery permitted
      A->>A: Check verifier lease, publication fence, rights and cancellation
      A->>A: Commit lineage, release and settlement event
      A-->>D: Committed artifact reference
      U->>D: Request artifact
      D-->>U: Reauthorised download and scoped report
    end
  end
```

Every terminal branch records consumption and reconciles the reservation using the approved policy. Cancellation does not imply a particular customer charge. A transport retry reuses the request key. A new execution attempt has a new ID.

## Privacy and deletion

```mermaid
sequenceDiagram
  actor U as Owner
  participant P as Privacy service
  participant R as Project authority
  participant S as Stores and processors
  U->>P: Request deletion
  P->>R: Verify ownership, purpose and holds
  R->>R: Restrict access, revoke grants and fence late work
  P->>S: Dispatch authorised per-class removals
  S-->>P: Receipts, outstanding backups or holds
  alt Outstanding dependencies
    P-->>U: Pending or held with permitted explanation
  else All required evidence recorded
    P-->>U: Confirm scoped completion
  end
```

Preserve only records covered by approved obligations. On recovery, reconcile deletion records before reopening any restored data.
