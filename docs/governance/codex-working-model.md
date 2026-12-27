# Codex working model and delegation notes

## The distinction
GPT Astra is the model. Codex is the development harness/environment that provides repository, terminal, tool, task and (where available) multi-agent capabilities. The model alone does not imply filesystem or terminal access.

## Repository files
- `AGENTS.md`: concise always-relevant instructions; keep it lean because Astra guidance recommends against bloated instructions.
- `.agents/skills/<skill>/SKILL.md`: narrow workflow instructions with short descriptions; use progressive disclosure.
- `GOALS.md`: product outcomes and non-goals.
- `PLANS.md`: staged delivery sequence.
- `prompts/`: copy/paste task prompts.
- `roles/`: specialist role charters for delegation/review; not an auto-registration folder by itself.
- `harness/`: task plans, contextual decisions, build log and code review notes.

## Multi-agent use
If Codex multi-agent controls are available in the selected environment, use them for independent bounded tasks. The parent/lead session must synthesize results, avoid overlapping writes and validate integrated changes. If multi-agent controls are not present, run focused separate tasks/threads using the role charters. Subagents do not broaden permissions; all inherit the environment's access and constraints.

## Astra prompt style
Provide a clear objective, relevant requirements, constraints, allowed work, done conditions and expected report. Do not front-load all project documentation for every task. Point Astra to the precise docs/requirements needed. Let it inspect the repo and run appropriate local tests without repeatedly asking for approval when safe; retain explicit approval for external, paid, destructive, production or sensitive-data actions.
