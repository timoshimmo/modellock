# Prompt 12 review · 31 December 2026

[Scope and trace](../../docs/stage-1/conversation.md) · [Test plan](../build/stage-1-prompt-12.md) · [Evaluation](../stage1/ai/eval/README.md)

Independent Codex QA reproduced two defects during development. Replaying history called the interpreter, which could prevent recovery during an outage. The executor also evaluated the scene a second time after checking it. Replay now uses stored responses and validates their structure, context and plan locally. The state exposes the same scene that passed verification. Tests inject a planner timeout and mismatched rollback results. A second reviewer flagged mutable clarification context. Planner input is now copied and carried slots are checked against the originating request.

The clean archive check uses the current approval chain and compares both decoded outputs against Prompt 11. Its hashes are versioned separately from the historical Prompt 11 manifest. The controls cover expiration at the boundary, substitution even after rehashing, concurrent retry, rejection, replacement, restart, rollback, phone and laptop layouts, and exact evaluated matches. Automated test approvals are synthetic. Retain the pinned checkout and database on unexpected model or code drift. Release authorities and the unresolved Stage 0 decisions remain unchanged.
