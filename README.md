# MODELLOCK ChatGPT Astra + Codex Prompt Engineering Kit

**Run the local synthetic prototype** · [Stage 1 instructions, limitations and evidence](docs/stage-1/README.md).

**Purpose:** a staged engineering prompt system for building MODELLOCK by Echiche with ChatGPT Codex and the current GPT Astra model available to the engineer.

**Reference baseline:** Master PRD v1.3; feature PRDs 001–012 v1.3; PRD-013 v1.1; complete documentation pack v1.3; and the supplied independent audit/revision materials. The source documents are preserved under `docs/product-source/`.

> This kit is designed for a coding environment that can inspect and modify the repository (Codex desktop/local, CLI, IDE extension, or eligible Codex Cloud workspace). Ordinary ChatGPT chat with an Astra model selected does not, by itself, grant direct access to a local source-code folder or terminal. If the engineer is using ordinary chat only, use the prompts for planning/review and provide files or diffs manually; perform repository edits and tests in Codex or another connected development environment.

## Astra model and Codex: what each part does

- **GPT Astra** is the model/reasoning engine. Choose the latest Astra version available in the engineer's ChatGPT/Codex model selector. As of 25 December 2026, OpenAI's model-selection documentation references GPT-6.3 Astra; availability and naming can change by plan, workspace and rollout.
- **Codex** is the coding environment/agent harness that connects the model to a repository, terminal, tools, isolated tasks and code review. Use Codex desktop, CLI, IDE extension or Codex Cloud for actual software development.
- **`AGENTS.md`** carries concise, durable repository instructions.
- **`.agents/skills/`** contains narrow, reusable workflows with progressive disclosure.
- **`roles/`** contains reusable specialist role charters. These are not automatically registered subagents; invoke them through available Codex multi-agent controls or as separate focused tasks.
- **`GOALS.md`** describes durable product outcomes; **`PLANS.md`** holds the staged roadmap; **`prompts/`** holds ordered execution prompts.

This structure follows OpenAI's current Astra/Codex guidance: keep AGENTS.md focused, avoid bloated skill descriptions, use repo-local skills for narrow workflows and delegate genuinely independent tasks. See the reference links at the end.

## Installation and use

1. Back up the existing MODELLOCK repository and confirm it is under Git version control.
2. Extract this kit and copy/merge its contents into the repository root. Preserve existing project files. If `AGENTS.md`, `GOALS.md`, `PLANS.md`, `PROMPTS.md` or `.agents/skills/` already exist, inspect and merge with a diff; never overwrite unreviewed work.
3. Confirm the product source documents exist under `docs/product-source/`. The kit includes the files supplied for this engagement.
4. Open the repository in **Codex** (desktop, CLI, IDE extension or Cloud environment). Select the latest available Astra model. Use a higher reasoning setting for architecture, geometry, security and gate reviews; normal/medium settings may suffice for bounded implementation tasks.
5. Start with `prompts/00-activate-engineering-organisation.md`, then `prompts/00-start-here-and-install.md`.
6. Run the prompts in numerical order, one bounded task at a time. Do not paste all 25 prompts as a single instruction.
7. Inspect diffs, tests, approvals and outputs before accepting each milestone. Commit important checkpoints before opening a new Codex Cloud task/workspace; tasks have isolated working files.

## Stage prompt sequence

| Order | Prompt | Purpose | Gate |
|---|---|---|---|
| 00A | `00-activate-engineering-organisation.md` | Establish Codex mode, lead engineer and specialist delegation approach | Confirm repo/tool access and agent availability |
| 00 | `00-start-here-and-install.md` | Repository and governance setup | Inventory complete; existing work safe |
| 01 | `01-source-ingestion-and-requirements-inventory.md` | Extract requirement and decision map | All 13 PRDs inventoried |
| 02 | `02-audit-reconciliation-and-blocker-register.md` | Reconcile audit against v1.3 | Owners/evidence for all blockers |
| 03 | `03-system-architecture-and-decision-records.md` | Evaluate architecture and ADRs | Foundational decisions approved |
| 04 | `04-brand-ux-and-design-approval-gate.md` | Brand/UX/design-system design gate | Founder/Product approval of visual system |
| 05 | `05-stage-0-program-plan.md` | Stage 0 feasibility planning | Fixtures, owners, hardware/access ready |
| 06 | `06-stage-0-ifc-fbx-compatibility-lab.md` | All nine source apps and available export routes | Repeatable route evidence |
| 07 | `07-stage-0-canonical-scene-prototype.md` | Canonical scene, coordinates and IDs | Schema/contract decision reviewed |
| 08 | `08-stage-0-geometry-assurance-prototype.md` | Immutable baseline and geometry comparator | Positive/negative evidence and profile review |
| 09 | `09-stage-0-renderer-and-gpu-benchmark.md` | Renderer and GPU economics benchmark | Evidence-backed recommendation |
| 10 | `10-stage-0-exit-review.md` | Stage 0 independent gate | Human approval for Stage 1 |
| 11 | `11-stage-1-flagship-technical-prototype.md` | End-to-end controlled prototype | Stage 1 acceptance evidence |
| 12 | `12-stage-1-ai-plan-and-approval-workflow.md` | Grounded AI proposal and approval | AI/policy safety tests pass |
| 13 | `13-stage-1-render-verify-end-to-end.md` | Render and verification vertical slice | Repeatable end-to-end evidence |
| 14 | `14-stage-1-exit-review.md` | Stage 1 gate | Human approval for Stage 2 |
| 15 | `15-stage-2-identity-projects-and-security.md` | Accounts, projects, tenancy, privacy | Security/privacy gate for pilot data |
| 16 | `16-stage-2-ingestion-and-registry.md` | Production import and registry | Import/eligibility/publishing rules approved |
| 17 | `17-stage-2-workspace-and-design-system.md` | Responsive workspace | Design and accessibility sign-off |
| 18 | `18-stage-2-conversation-and-operation-control.md` | Conversation, plan, approve, execute, rollback | AI evaluation and deterministic controls pass |
| 19 | `19-stage-2-materials-render-queue-and-output.md` | Materials, rendering, jobs, reports | Renderer/GPU/output policies approved |
| 20 | `20-stage-2-metering-admin-and-analytics.md` | Entitlements, ledger, analytics, admin | Commercial and data policies approved |
| 21 | `21-stage-2-integration-qa-and-pilot-readiness.md` | Independent pilot-readiness validation | All evidence and human approvals signed |
| 22 | `22-stage-3-evidence-led-expansion.md` | Evidence-based expansion | Pilot evidence/business case accepted |
| 23 | `23-release-regression-and-operations-review.md` | Release and operations review | Release approvers sign off |

## Specialist teams

The 16 role charters in `roles/` cover product/architecture, requirements, design, frontend 3D, backend, BIM interchange, canonical scene graph, computational geometry, AI, PBR/materials, rendering/GPU, DevOps/SRE, security/privacy, QA/compatibility, data/analytics/billing and technical documentation/release.

Use multi-agent delegation for independent bounded tasks, e.g. one role audits PRD requirements, another evaluates importer options and another builds a test strategy. Keep shared schema, contract and implementation writes under a single integration owner.

## Required founder approvals

The engineer should not ask the founder to make routine coding decisions. The founder/product sponsor should approve product scope, user-facing assurance claims, major user workflow changes, final brand/visual identity, customer-data purpose and consent, pilot/commercial terms and release entry. Technical leads and qualified specialists should recommend and sign off engineering decisions, security controls, geometry methods, format licensing and renderer/GPU feasibility. Legal/privacy sign-off must come from an appropriately qualified reviewer where required.

## Important unresolved gates

The audit file was prepared against a v1.2 pack. Reconcile each finding with v1.3; do not treat old findings as automatically open or resolved. The documentation itself still flags unapproved choices, including geometry tolerance/comparison profiles, import criticality and render eligibility, canonical scene and coordinate contract, machine-readable APIs/events, security/privacy approvals and production renderer/GPU envelope. PRD-013 remains a requirements brief, not a final visual asset pack. Close or formally time-limit/accept the relevant blockers before production or customer-file pilot work.

## What “done” means

A feature is done only when the relevant requirement is mapped to implementation, UI/API/data artefacts, test and evidence; acceptance criteria pass; security/design/specialist reviews are completed where required; and the correct human gate owner approves. A working screen, successful build or unverified render is not enough.

## Official references (check for updates)

- [Codex overview](https://openai.com/codex/)
- [Using Codex with your ChatGPT plan](https://help.openai.com/en/articles/11369540-using-codex-with-your-chatgpt-plan)
- [Using Codex Cloud](https://help.openai.com/en/articles/20001545-using-codex-cloud)
- [Choosing a model in ChatGPT](https://help.openai.com/en/articles/20001354-choosing-a-model-in-chatgpt)
- [Rethinking skills and prompts for GPT-6 Astra](https://developers.openai.com/blog/rethinking-skills-and-prompts-for-gpt-6-astra)
- [Codex skills and repo-local workflows](https://developers.openai.com/blog/skills-agents-sdk)
- [Codex multi-agent guide](https://developers.openai.com/api/docs/guides/agents-api/multi-agent)
- [Codex development workflow cookbook](https://developers.openai.com/cookbook/examples/codex/iterating-development-workflows-with-codex)
