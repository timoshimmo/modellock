# Prompt 00 setup report

27 December 2026 · Engineering kit 1.0 · Codex Cloud · Baseline `844b635`

## Installation

The [repository inventory](repository-inventory.md) records the README-only baseline and the working tree before setup. The kit README replaces the initial placeholder, retained in Git history. No competing instructions, registers or project code required a merge. The 89 supplied files retain their relative paths. The only addition within those files is the setup entry appended to the build log.

The lead integrated two independent assignments. The Requirements Guardian checked document controls and prepared the [source register](source-document-register.csv). QA/Release inspected the repository and developer instructions. Codex exposes four concurrent slots including the lead, leaving up to three simultaneous delegated tasks. The 16 charters are assignment briefs. Eight skill files were readable, and the lead used the PRD traceability workflow.

## Controlled records

- The source register covers all 19 files under `docs/product-source/`. The supplied manifest covers 18, with its own digest recorded separately. The Master and 13 individual PRDs are drafts. Keep the original files unchanged.
- The [initial traceability register](../requirements/requirements-traceability.csv) uses the kit template. It contains 181 functional requirements from PRDs 001–013 and 12 Master §11 NFRs. Each row is documented only. Explicit mapping tables supply QA IDs for 167 rows. The 14 C2 rows and 12 NFRs have no link in those tables. Do not pair tests by numbering alone.
- Priorities are blank for the 12 NFRs and four PRD-013 §9 rows whose tables omit priority. Other blank fields await evidence or assignment. No implementation or executable tests exist to link. Prompt 01 should extend this seed with acceptance criteria, decisions, other requirements and test coverage. Reuse the governance source register when providing the requirements-side index to avoid divergent copies.
- The [blocker register](blocker-register.csv) uses the kit template and local IDs ML-A10-01 through ML-A10-10 for Master v1.3 §A10. Owners and closure evidence come from that table. Prompt 02 must assess outstanding evidence, severity, approvers and dependencies against v1.3 before assigning audit outcomes. The independent audit covers v1.2.

## Verification

Run from the repository root. The following checks passed during installation.

| Check | Result |
| --- | --- |
| `git status -sb`, `git branch -avv`, `git ls-remote --heads origin` | Local and remote main agreed at intake. |
| `grep -E '^[a-f0-9]{64} ' docs/product-source/SHA256-MANIFEST.md \| sha256sum -c -` | 18 of 18 matched. |
| Python 3 zipfile, hashlib and XML checks | All 89 kit paths checked against the upload. All 19 registered file digests matched. All 16 revision archive documents matched standalone copies. The compiled pack's 14 control records matched individual controls. |
| Python 3 CSV and DOCX table comparison | 193 distinct source document and FR/NFR ID pairs, 193 register rows, zero missing or extra pairs. Ten handoff decisions recorded. |
| `git diff --cached --check` | No whitespace errors. |

Application tests and builds were not run because the repository has no such targets. Setup required no package installation, production service access, infrastructure or architecture changes. Product, security, design and release approvals remain with the designated reviewers. Keep confidential source material restricted to authorized collaborators.
