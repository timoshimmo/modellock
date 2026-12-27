# MODELLOCK repository inventory

## Prompt 00 baseline

The Codex Cloud checkout at `/workspace/modellock` had one local branch, `main`, and one remote-tracking branch, `origin/main`. Both pointed to `844b635` (Initialize Modellock with a README). The only committed file was a short `README.md` stating that no dependencies or services were required.

Before register creation, the working tree already contained the extracted v1.0 engineering kit. Its expanded `README.md` was an unstaged modification. All other kit paths were untracked. There were no staged changes or competing committed governance files. Preserve the working copy during integration. A checkout of the baseline commit alone omits the kit and source documents.

## Working tree at intake

| Area | Observed contents |
| --- | --- |
| Developer instructions | `AGENTS.md` defines project invariants and change control. `GOALS.md` and `PLANS.md` define goals and sequencing. `PROMPTS.md` indexes bounded tasks. `README.md`, `KIT_VERSION.md` and `FOUNDER_CONTROL_GUIDE.md` describe setup, version and oversight. |
| Product sources | `docs/product-source/` contains 16 DOCX files, one revision ZIP, a README and a SHA-256 manifest. See the [source register](source-document-register.csv) for individual records. |
| Governance | `docs/governance/codex-working-model.md` was present. The controlled source, blocker and traceability registers were absent at intake. |
| Delegation | `ROLE_DIRECTORY.md` lists 16 matching briefs in `roles/`. The lead assigns independent scopes and integrates findings. |
| Workflow | `prompts/` contains 25 stages and activation prompts. Four files in `harness/` cover planning, context, review and the build log. Eight files in `templates/` include three CSV templates. |

All eight local skill definitions under `.agents/skills/<name>/SKILL.md` were readable. They cover architecture-decision-review, compatibility-lab, design-system, geometry-assurance, prd-traceability, release-gate, render-benchmark and secure-file-ingestion. File readability alone establishes neither automatic discovery nor execution.

## Evidence and limits

- `git status -sb`, `git branch -avv`, `git ls-tree -r --name-only HEAD` and `git show HEAD:README.md` established the baseline above.
- A recursive file inventory excluding `.git` found only Markdown, CSV, DOCX and ZIP files. Python 3 read the seven instruction and directory files listed below and all eight skills as nonempty UTF-8 text. The check passed.

```python
from pathlib import Path
names = "AGENTS.md GOALS.md PLANS.md PROMPTS.md README.md FOUNDER_CONTROL_GUIDE.md ROLE_DIRECTORY.md"
skills = sorted(Path(".agents/skills").glob("*/SKILL.md"))
assert len(skills) == 8
for path in [*map(Path, names.split()), *skills]:
    assert path.read_text(encoding="utf-8").strip()
```

No application, service, package manifest, dependency lockfile, build script, CI workflow, infrastructure configuration, executable test suite or compatibility fixture corpus was present in the checkout. The build harness contains planning instructions. Product builds and tests were **NOT_RUN** because there were no targets. No runtime, architecture, compatibility or release claim follows from these checks.
