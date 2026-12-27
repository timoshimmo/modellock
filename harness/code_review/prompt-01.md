# Prompt 01 verification · 27 December 2026

Scope is source indexing against f853b4c. See [coverage by PRD](../../docs/requirements/README.md#coverage-by-source) and [exceptions](../../docs/requirements/open-requirements-and-conflicts.md).

## Source checks

From the repository root, the following checks passed.

```sh
grep -E '^[a-f0-9]{64} ' docs/product-source/SHA256-MANIFEST.md | sha256sum -c -
cmp docs/governance/source-document-register.csv docs/requirements/source-document-register.csv
cmp docs/governance/product-decision-register.csv docs/requirements/product-decision-register.csv
git diff --exit-code f853b4c -- docs/product-source
git diff --cached --check
```

One-off Python 3 checks used zipfile, ElementTree, hashlib and csv. The 19 register digests matched disk, including the manifest. All 16 DOCX files inside the revision ZIP matched their standalone copies byte for byte. Reading word/document.xml in body order, concatenating text runs within paragraphs and cells, and ignoring empty paragraphs yielded the same 1,847 blocks in the combined pack and the ordered Master plus PRDs 001–013. This compares content and table structure, not page layout or images.

## Inventory checks

- Compared source FR, NFR, T and QA ID sets per PRD to the CSVs. No missing, unexpected or duplicate source IDs. Verified 1,306 unique matrix rows against source block and row positions, including 24 Appendix C introductory clauses. All 181 FRs have acceptance text.
- Verified each of 293 distinct test IDs and its expected assertion against the test table or mapping row. Cross-checked all 178 unique requirement/test pairs in both directions and recomputed coverage per PRD. These checks establish documentary links only.
- The Requirements Guardian reviewed decision provenance and the audit baseline. The architect checked module dependencies, operations and logical contracts. Technical documentation checked roles, screens and journeys. Independent QA rechecked numbered requirements, tests and explicit links. The lead integrated the results and verified the final locators and CSV shapes.

No software tests ran. The inventory contains no product implementation, measured results, release sign-off or audit disposition. Review module context and candidate story associations with Product and QA before using them for approval.
