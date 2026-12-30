# Programme A · Revit operator handoff

**30 December 2026. Awaiting an operator record.** The sponsor confirmed no record is available. The [local census](evidence.json) reports missing metadata on both routes. No authoring, workstation access, model transfer, independent host trial or publication has been authorized by this exercise.

## First return from the sponsor

Identify an authorized Revit operator, the permitted workstation, installed edition and exact About build, applicable seat scope, independent reviewer and permission references for the original [geometry and interior designs](../oracle/README.md). Use redacted role IDs and opaque restricted record references. Return through an approved private channel only. Never provide credentials, licence keys, actual model or texture files, account screenshots, signed URLs or customer identifiers here.

## Operator and reviewer workflow

1. Copy [R01-IFC](R01-IFC.json) and [R01-FBX](R01-FBX.json) to separate private working files. Keep populated files outside Git. Each describes one proposed build path, both source designs and their settings. The [discovery notes](../vendor/README.md) distinguish a documented exporter from an installed one. Use the actual build and observed preset. A disabled, undocumented or unconfirmed feature stays unresolved. For bridges create a separate chain record under the [access protocol](../../../docs/stage-0/access.md). These forms cover direct paths only.
2. Record the release year separately from the full application build. The local parser recognizes a dated build like YYYYMMDD_HHMM or a four-part product version starting with two digits. For other forms require manual review. Configuration and vendor references must resolve to dated, redacted evidence in the controlled store, including settings digest, loaded exporter, mappings and external dependencies. Distinguish a proposed FBX variant from an observed file header. No export is required to submit metadata.
3. Use identical source references for the same family on both routes where possible. Provide separate design and independent measurement plan references for FX01 and FX02. Preserve the reason for any explicit absence. A geometry-only design still needs a reviewed zero-companion inventory and scope record. Include any proposed view introduced solely for export. Rights cover the described use, storage region, deletion, derivatives, maps and redistribution restrictions. Keep unsupported fields unresolved rather than guessing.
4. An independent reviewer checks sponsor, operator, seat, host, toolchain, storage, fixture and companion terms against original records. Complete a private [IFC review](R01-IFC-review.json) or [FBX review](R01-FBX-review.json) only after those checks. Use matching restricted references, a current boolean and validity per grant. Use YYYY-MM-DD UTC dates, with exclusive expiry. Set the campaign end no later than the first grant expiry and the retention deadline no later than that end. Verify the proposal digest independently over sorted compact JSON using the [digest function](preflight.py). Bind the receipt to the digest, reviewer and actual grant evidence in the controlled store. Reissue on any change.
5. Run the checker offline on the authorized workstation. The following names represent private paths. No project files are read. Use Python 3.12 on Linux with regular UTF-8 JSON files up to 64 KiB. The commands below assume the repository root and an absolute private directory in PRIVATE.

```sh
tool=harness/r6/revit/preflight.py
python -B "$tool" --route R01-IFC --metadata "$PRIVATE/ifc.json"
python -B "$tool" --route R01-IFC --metadata "$PRIVATE/ifc.json" --review "$PRIVATE/ifc-review.json"
python -B "$tool" --route R01-FBX --metadata "$PRIVATE/fbx.json" --review "$PRIVATE/fbx-review.json"
python -B "$tool" --pair "$PRIVATE/ifc.json" "$PRIVATE/fbx.json" "$PRIVATE/ifc-review.json" "$PRIVATE/fbx-review.json"
```

Missing review returns exit 2 even with a complete proposal. In that case review_digest identifies the proposal for the independent check. Malformed or incomplete data returns BLOCKED. Exit 0 in reviewed mode means REVIEW_ONLY. The comparison requires two reviewed records and tests shared workstation and source references. Differences require separate treatment. No-argument mode prints the frozen blank-template census and returns zero if it reproduces. It never searches for private records.

This parser checks metadata consistency. It cannot verify an entitlement, receipt authenticity, version support or identity. A self-supplied receipt has no authority. No successful result issues a permission, unlocks processing or changes the registry. Programme B remains pending by direction. After separately authorized validation, use the [programme C protocol](../../../docs/stage-0/external-validation-r5.md), [run sheet](../../r5/external/operator.csv) and [instance schema](../../../docs/stage-0/fixture.schema.json) for actual export hashes, counts, distinct instance IDs, companions and loss reports. Do not route new inputs to the pinned synthetic workers.
