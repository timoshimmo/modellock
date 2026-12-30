# R11 · Two-reviewer rehearsal for R10 Quick Preview

**Human review NOT_RUN. Delivery BLOCKED.** This is a private preparation exercise for E07 and Prompt 10 criterion 11. Use only the generated [R10 unfiltered comparison](../../r10/views/README.md), first pass, seed 710. Exclude the omitted-caster challenge and filtered study. No independent signatures, calibrated import, Final profile or release decision follow from this exercise.

[Preparation](packet.py) checks the archived report and plate against SHA-256 pins, splits five rows and two engine columns into ten 640 × 360 RGB images, retains the sRGB intent, and verifies exact decoded pixel equality. The [public record](evidence.json) contains an aggregate digest of the sorted PNG hashes. No reviewer names, assignment tokens or scores are stored there. Recheck locally from the repository root with the lab Pillow build.

```sh
set -eo pipefail
python -B -m unittest discover -s harness/r11/blind -q
python -B -m harness.r11.blind.packet | cmp - harness/r11/blind/evidence.json
```

## Private QA workflow

1. After confirming rights, reviewer independence and a restricted local storage location, use `python -B -m harness.r11.blind.packet "$private_dir/new-review"` with a nonexistent destination under the private directory. Seal the printed private.json digest separately. Pair order, within-pair order and opaque filenames are randomized independently in slots A and B. Keep the custodian index and slot identities private. Only the respective slot and an approved neutral reference should be available to each reviewer. There is no automatic sharing. Access to the source plate, hashes or visual engine cues can break masking.
2. Follow the [benchmark rubric](../../../docs/stage-0/benchmark.md) with equal zoom and colour handling. Rate material and UV fidelity, lighting and shadows, reflection and transparency, detail and noise, and colour consistency from 0 (unusable) through 1 (major defect), 2 (minor defect) and 3 (no observed defect). Supply a reference to a separately retained annotated example for any defect. If unsupported, leave the score null and document the limitation. Incomplete sheets cannot proceed. Never replace missing observations with a perfect score.
3. Preserve original returns, assignments, independent reviewer references and return hashes separately. On restricted copies with the corresponding sheet.json in each slot, call `validate(root, index_pin, {"A": (actor_a, digest_a), "B": (actor_b, digest_b)})` from the packet module using a pathlib.Path. Any error leaves review unresolved. The function checks distinct references, receipt hashes, unique candidates, exact pair membership, original image bytes and complete fields. It cannot authenticate identity, signatures, evidence quality or authority. Keep disagreement output private, retain all original limitations and dissent and require independent adjudication even on agreement. Test vectors are synthetic.
