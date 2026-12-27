# Prompt 05 planning review · 27 December 2026

Baseline 3c9086e. Interoperability compared 18 cells against the source matrices. Scene and Geometry reviewed E04–06. Rendering and Finance planning covered E07–08. An independent read of the integrated corpus, lab, run record and trace map confirmed 41 request IDs and 171 unique planned rows across nine experiments.

| Review finding | Disposition |
|---|---|
| Medium · ING-FR-002, SEC-FR-004 · admission wording could exclude screening denials | Lab now binds a rights-cleared intake record before scene admission. |
| Medium · ING-FR-003, REG-FR-002 · LAB requests have no app or format at planning time and converted files need intermediate hashes | Corpus requires actual generation metadata on intake and conversion digests in settings references. |
| Low · REG-FR-006 · E09 replay scope ambiguous | Any family may be independently replayed subject to rights. |

Reproduce from repository root with Python 3 and jsonschema supporting Draft 2020-12. The checker targets this planning snapshot. Preserve historical results separately as trials begin.

- `python harness/code_review/check_prompt_05.py` passed. Verified 19 registered hashes, route coverage, catalogue and schema agreement, one shape control and three rejection cases, source joins, local document links, blocker references, 24 mutations and 14 exit rows.
- `grep -E '^[a-f0-9]{64} ' docs/product-source/SHA256-MANIFEST.md | sha256sum -c -` passed for all 18 manifest entries.
- `git diff --cached --check` passed before commit.

These are documentation and record-format checks only. No accepted fixtures, parser runs, compatibility results, spend, engine selection, human approvals or gate changes. First follow-up is Prompt 06 route discovery and lab review.
