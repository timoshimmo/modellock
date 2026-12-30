# R8 · Private comparison preparation

**No human scores collected.** Prepare only from the four generated local FX02 plates after checking the R8 manifest and replay. Keep the custodian directory, engine assignments, image digests and reviewer identities in restricted storage. No automatic sharing or intake. Use Python with Pillow.

```sh
python -B -m unittest discover -s harness/r8/blind -q
root=$(mktemp -d)/review
python -B -m harness.r8.blind.packet "$root"
```

[Preparation](packet.py) prints the SHA-256 of private.json. Seal that digest separately. Each slot A and B receives four byte-identical, randomly named, plain RGB frames and its own sheet. Two candidates in each pair use the same engine. Pair order and order within each pair are independently randomized per slot. A fresh run produces a new assignment. The source frames must differ and have no ancillary PNG chunks. Exclude the labelled comparison, source files, private.json and other slot from the reviewer's view. File size, visual cues or access to the original materials can compromise masking. Restrict access accordingly.

Use two separately verified reviewers, the same display transform and zoom, a neutral fixture reference and the [R8 experiment's governing rubric](../../../docs/stage-0/benchmark.md). Score each frame separately. For each of material and UV fidelity, lighting and shadows, reflection and transparency, detail and noise, and colour consistency, 0 means unusable, 1 major defect, 2 minor defect, 3 no observed defect. Record an annotated defect reference for every affected frame. Leave any unsupported dimension null, note the limitation and withhold completeness. Never impute perfect scores for absent features. Preserve each original return and its independently recorded receipt digest. Do not overwrite the sealed originals. Validate on restricted copies with each returned sheet in the corresponding slot under sheet.json.

Using the [validator](packet.py), call `validate(root_path, index_digest, {"A": (reviewer_a_ref, sheet_a_digest), "B": (reviewer_b_ref, sheet_b_digest)})` with a pathlib.Path and independent custodian records. Any exception means unresolved. The validator checks identity references for duplication, hashes, assignments, copied bytes, score completeness and defect references. It returns disagreements per candidate for private QA adjudication. Preserve dissent, limitations and reviewer rationale separately. An unchanged score is not proof of quality. The tool does not authenticate identity, authority or signatures and never promotes eligibility, geometry verification or delivery. A numerical comparison cannot replace missing human judgment.
