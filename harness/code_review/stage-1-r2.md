# Stage 1 R2 • independent Prompt 14 review

1 January 2027 UTC · [Decision matrix](../../docs/stage-1/remediation-r2.md) · [Plan](../build/stage-1-remediation-r2.md) · [Validation log](../stage1/r2/validation.txt)

Six separate reviewers challenged the local implementation and synthetic evidence during R2. Their work included temporary fault injection, direct binary inspection and clean CLI runs. The integration session applied corrections, refreshed the receipts and repeated checks. These are engineering reviews within one workspace. Independent infrastructure, customer acceptance and human release approval remain outstanding.

| Review | Challenge and disposition |
|---|---|
| Geometry | The [FBX probe](../stage1/r1/geometry.py) reconstructed both scene inputs. Additional binary checks matched 1,190 polygon boundaries to 2,948 oriented triangles. All 79 meshes share a world matrix. The executor helper tolerated extra root fields or reordered objects and raised a key error on missing faces. [Strict result tests](../../prototype/tests/test_readiness.py) now require rejection of all three. |
| Interoperability | The reviewer checked 19 raw exchange and camera values and 68 parent compositions. Four unsupported inputs were denied before launch. The [five panel imports](../stage1/r2/assets/README.md) reproduced actual asset loss. A retained image link could point at missing bytes. No licensed or multi-camera claim follows. |
| AI and Security | Eleven malformed requests were denied before body read or mutation. Unregistered planner drift now blocks new turns and approvals before dispatch, while rejection and rollback remain available. A false non-plan statement and guidance timeout exposed additional failures. The [service tests](../stage1/r2/ai/test_service.py) now reject the statement and preserve a refusal on timeout. Registered model changes still require a migration or original checkout. |
| Rendering | Both profiles matched the earlier decoded pixels. A trial patch-based check wrongly rejected the original colour and accepted six altered images including a wrong tint published locally. It was removed. The reviewer retested [tint-specific RGB checks](../../prototype/render/verify.py) against both originals and seven alterations. All alterations failed, including native-size clay substituted for sage. Zero previews were saved for the substitution. Exact local references do not evaluate visual quality. |
| Frontend UX | [Chromium checks](../stage1/r1/ux.py) covered touch and keyboard, focus, live and saved corruption and refresh. Additional inspection matched 79 object records and the film and frame values. A swapped report was withheld. An empty incomplete-object list rendered blank. It now reads “None recorded”. Physical devices, assistive technology and other browsers remain pending. |
| QA | Changed worker references, missing completion time and stale job fields initially produced generic errors. Comparing with admission records and validating terminal shape gave specific denials on 11 of 11 altered receipts. The local deadline now starts after claim. A clock jump at claim previously stranded a queued job and now results in retryable failure. The [handoff checker](../stage1/r2/external/readiness.py) now denies placeholder reviewers and public directories. Actual witness and signature verification remain external. |

## Reproduction

Run from the repository root with the [local dependencies](../../docs/stage-1/README.md), a clean checkout and the pinned Lab 06 dependencies. The following commands cover the integrated validation. During R2 the component commands in check.sh ran in separate batches to capture the new evidence before sealing its manifest. Keep the generated browser archive separate from private metadata.

```sh
bash harness/stage1/check.sh
ML06_DEPS=/tmp/ml07deps bash harness/stage1/exit/regression.sh
/tmp/style07/bin/ruff check prototype harness/stage1
/tmp/style07/bin/ruff format --check prototype harness/stage1
git diff --cached --check
```

The [handoff instructions](../stage1/r2/external/README.md) cover the negative CLI trial. Blank check returns 2. Only blank results and public synthetic data belong in the repository. A dry run of a complete chain uses disposable synthetic records in the unit tests. No external operator, data transfer, grant, approval or budget was simulated as real.

The [CPU references](../../prototype/render/raster.json) were measured from the pinned worker's PNGs with Pillow. The first Preview and Detail pair were also compared to earlier controls. To repeat the full matrix separately, run `python -B -m harness.stage1.r2.rasters`. Keep each profile and colour distinct. Different results require review, even if they appear similar.

**Stage 2 entry — FAIL.** Preserve the inherited holds, avoid external ingestion and obtain independent decisions in the specified order.
