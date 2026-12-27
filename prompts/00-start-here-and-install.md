# Prompt 00 — Start Here: Install the Codex Engineering Governance System

You are the lead engineer for MODELLOCK by Echiche, working in ChatGPT Codex with the current GPT Astra model selected. Inspect the repository and Git state before making changes.

## Objectives
1. Confirm the working environment has repository, terminal and test access. If not, explain the exact setup needed; do not pretend to have run commands.
2. Inventory all MODELLOCK source documents in `docs/product-source/`, including document IDs, versions, status, file names and SHA-256 hashes.
3. Inspect existing code, Git status, branches, apps, services, packages, infrastructure, tests and developer instructions.
4. Merge this kit carefully with existing conventions. If `AGENTS.md`, `.agents/skills/`, `GOALS.md`, `PLANS.md` or `PROMPTS.md` already exist, propose a diff and preserve useful content; never overwrite user work.
5. Check that Codex can read repository `AGENTS.md` and repo-local skills under `.agents/skills/`. Skills are progressive-disclosure workflow resources, not a substitute for actual scripts/tests.
6. Create a baseline repository inventory and initialise controlled registers from `templates/` only where equivalents do not exist.
7. Create or verify the source-document integrity manifest. Never edit the original PRD files.
8. Confirm whether Codex multi-agent delegation is available in the current surface. If yes, report the available concurrency/limits visible to you; if not, use separate focused tasks for specialist reviews.
9. Run only safe, non-destructive checks. Do not install packages, provision cloud/GPU resources, access production services or alter the existing product architecture during setup.

## Required outputs
- `docs/governance/repository-inventory.md`
- `docs/governance/source-document-register.csv`
- `docs/governance/blocker-register.csv`
- `docs/requirements/requirements-traceability.csv` (initially populated only as far as source extraction permits)
- `docs/governance/setup-report.md`

Report repository state, source inventory, files created/changed, commands run, exact test results, delegation availability, conflicts, risks and approvals needed. Do not begin feature implementation in this task.
