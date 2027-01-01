# Stage 1 R3 • independent Prompt 14 review

1 January 2027 UTC · [Plan](../build/stage-1-remediation-r3.md) · [Matrix and actions](../../docs/stage-1/remediation-r3.md) · [Validation log](../stage1/r3/validation.txt)

Six reviewers challenged the R3 controls separately from their implementers. All worked in the same Codex environment. These findings are engineering observations on public synthetic inputs. No one attested an external host or granted release authority.

| Review | Independent observation and disposition |
|---|---|
| Geometry | The reviewer reconstructed rotations, scales, hierarchy and face assignments. Maximum absolute coordinate drift on both panels was 9.54 × 10⁻⁷ m. Maximum Euclidean displacement reached 1.28 × 10⁻⁶ m. Recomposition from parent and local matrices also differed. Keep imported world data authoritative. An inline sweep on two interim captures rejected 334 changes including a one-step floating point displacement per mesh and unapproved tints. The [three geometry tests](../stage1/r1/geometry.py) passed again on the final archive. |
| Interoperability | Six binary Model IDs and parent or root links matched, with 24 and 65 mm lenses. Active Wide was lost and both far clips changed. West's material order had already changed at export. The [nested test](../stage1/r3/bim/README.md) resolves each face through its own slot table. Four unsupported uploads and 29 malformed worker returns were denied. A list-valued verifier image caused an internal exception. The coordinator now denies it explicitly as VERIFICATION_BLOCKED. |
| AI and Security | One independent sweep exercised 36 accepted paraphrases and 288 unsafe variants, with no false proposal. A replacement invalidated the original plan. The [regression analysis](../stage1/r3/ai/README.md) separates decision correctness from help accuracy. Replay verifies registered refusal text without attesting the classifier's choice. Shared OS access remains a limitation. |
| Rendering | Two profiles on the R2 archive and first R3 capture matched the original RGB controls. Timestamp strings initially accepted impossible dates and seconds. After correction the reviewer denied 72 altered files across four controls, plus twelve targeted scene mutations. The [final verifier](../../prototype/render/verify.py) bounds ancillary data and rejects colour, geometry and orientation overrides. Plausible PNG timestamps have no billing or provenance authority. |
| Frontend UX | Chromium 156 exercised 390 × 844 touch and 1440 × 960 keyboard. The [probe](../stage1/r1/ux.py) checked focus, immutable inspection, reports, corruption and refresh. Three scripted proposals at phone size confirmed that only explicit approval changed the scene. Typographic apostrophes were safely refused. Device, assistive technology and human acceptance remain pending. |
| QA | In 24 R3 cancellation races, 23 committed once and one cancelled without usage. No duplicate ledger row was observed. A hard link, compact date and reused witness initially passed metadata review. All three now block. Before the final correction, unpinned first-use custody could accept duplicate action fields or invalid screenshot bytes. QA repeated both substitutions and observed exit 2 with INVALID_CONTENT and no receipt. A valid but substituted screenshot still requires an independently recorded digest. |

## Validation and release

Run from the repository root using the [documented dependencies](../../docs/stage-1/README.md). The Stage 1 script includes the old label sets, R3 handoff, BIM, queue, custody, recovery, Chromium, geometry and exit checks. During capture the commands ran in batches so the new evidence could be checked before sealing it. The log collects the final successful components and excludes duplicate trials. The 334, 288, 72 and race counts above are additional exploratory probes and are excluded from the unit total.

```sh
bash harness/stage1/check.sh
ML06_DEPS=/tmp/ml07deps bash harness/stage1/exit/regression.sh
/tmp/style07/bin/ruff check prototype harness/stage1
/tmp/style07/bin/ruff format --check prototype harness/stage1
git diff --cached --check
```

The browser generated fresh Preview and Detail stills after the verifier correction. The [eight reference cells](../../prototype/render/raster.json) were rechecked using all eight previously rendered calibration images, including the original colour. No new GPU evidence is claimed. The first R3 intermediate run served as an additional pixel comparison only. The [signed receipt rehearsal](../stage1/r3/custody/README.md) uses a disposable key and a single-use in-memory challenge. The [queue rehearsal](../stage1/r3/queue/README.md) reuses the final Preview admission with synthetic completion markers and a virtual clock. Neither mechanism changes production access or creates a customer verification claim.

**Stage 2 entry — FAIL.** Keep the current allowlist and delivery block. External validation begins with the paired Revit records and a separately administered, witnessed environment. Reissue private forms against the [new build digest](../stage1/r3/blank.json). Review actual evidence and decisions before repeating the gate.
