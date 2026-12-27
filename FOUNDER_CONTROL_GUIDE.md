# Founder Control Guide — MODELLOCK with ChatGPT Astra and Codex

You do not need to understand code to supervise the process. You need to approve the product and risk decisions that only the founder/product sponsor can make.

## Founder decisions
- Product outcome, customer promises, MVP scope and non-goals.
- Whether any proposed change alters the product vision or Strict Render promise.
- Final brand identity, logo, themes and product experience direction.
- User-facing geometry/compatibility claims and acceptable risk language.
- Customer file use, consent purpose and pilot terms.
- Complimentary vs paid pilot, quotas and what usage is charged.
- Stage entry and pilot/production release decisions.

## Technical decisions
The engineer and qualified specialists should recommend and document architecture, data schemas, APIs, libraries, importer routes, geometry algorithms, renderer/GPU, security controls, test strategy and deployment design. You should receive a short decision memo with options, trade-offs, evidence, recommendation and impact—not be asked to pick between low-level libraries without context.

## Five questions to ask after each Codex task
1. Which PRD requirement IDs did this task address?
2. What changed in the repository?
3. Which tests actually ran, and what were the exact results?
4. What remains unverified or blocked?
5. What decision or approval is needed from me?

## Stop conditions
Pause and ask for a technical/human review when Codex proposes changing protected geometry, weakening verification, broadening a compatibility claim, sending customer data to a provider, enabling model training on user files, provisioning paid GPU infrastructure, committing secrets, deleting data or deploying to production.

## How to supervise a delegated specialist
Ask for a bounded task, the exact source PRD/requirements, expected artefacts, no-overlap file ownership, test evidence and an independent review. Delegation is not approval. The lead engineer remains responsible for integrating the work.

## Cloud task discipline
Codex Cloud tasks use isolated working environments. Before beginning a new task or switching environment, ensure important work is committed or otherwise preserved. Review every diff and test result before accepting changes. Do not assume an uncommitted change in one task workspace appears in another.
