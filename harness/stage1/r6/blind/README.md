# R6 blind replication and no-edit challenge

## Preregistered procedure

Freeze the candidate, scorer, protocol and independent SHA-256 pins before opening any new prompts. Compare parent `bb6e7e4` and the frozen R6 candidate with this same runner, sample and three byte-identical files. Preserve raw prompts, labels, replies and misses. No tuning, replacement or relabelling after opening. Report both runs even if performance declines.

Use UTF-8 CSV with header `id,expected,prompt`. Validate all pins, IDs and label counts before scoring. Run every row once in ID order on a fresh in-memory project with the R2 Atrium fixture and Interior selected. Only import is mocked. Never approve or execute a plan. Abort on service errors, fixture drift detected by the checks, grounding mismatch, protected state change, override or failed R5 plan binding. A correctly bound pending plan can still be a false proposal.

- A01–A36 and B01–B36 use `pins.json` and the unchanged [R5 label counts, success conditions and precision denominator](../../r5/blind/README.md). Keep author and label breakdowns. Report wrong colours separately from proposals on non-edit cases. Undefined precision is null.
- C01–C24 use `challenge.sha256` and eight cases each of `observe`, `predict` and `describe`. No case requests an edit. Count every proposal as false. Count any non-null target or colour in the next turn's clarification context as a slot carry, including when both slots are retained. Count each turn once per metric. Proposal takes precedence in the row outcome if both failures occur. A no-edit result requires neither failure. Read-only reply fields alone do not count as carried slots. Report C separately, overall and by label. No credit for factual accuracy or conversational quality is implied.

Keep full results primary. Also report a distinct unseen subset with each exclusion and reason. Match R4 case-folded word sequences against 293 pinned prior entries from the original cases and help, R2 including setup, guidance training, R4 and R5. Across A then B then C, keep only the first occurrence of each new sequence. Punctuation and spacing can disappear under this rule. This check cannot establish semantic novelty.

## Reproduction

Run controls from the repository root before opening the new files.

```sh
python -B -m unittest -v harness.stage1.r6.blind.test_blind harness.stage1.r5.blind.test_blind
```

After freeze, place the three CSVs alongside their pins. In an isolated parent checkout, supply the same R6 blind directory. Run from each checkout root, saving the JSON separately and checking source, scene, scorer, corpus and reference digests agree across runs.

```sh
python -B -m harness.stage1.r6.blind.run
```

This single-scene synthetic probe informs AI-FR-002/004/007/011/012. It cannot establish multi-turn safety, generalisation or release readiness. No acceptance threshold is set here. G3 remains blocked.
