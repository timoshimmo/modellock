# R4 operator metadata rehearsal

Use after separate rights and custody review in a restricted store. Local metadata only. This does not receive files, inspect licence keys, authenticate an operator, check signatures, establish legal rights or permit processing. A missing or untrusted input blocks even this rehearsal. No customer data. No public compatibility credit.

The [access register](../../../docs/stage-0/access.md) defines the operator handoff for REG-FR-008 through REG-FR-011. Run the synthetic example and negative controls from repository root with Python and jsonschema.

```sh
python -B -m unittest discover -s harness/r4/rights -q
python -B - <<'PY'
from harness.r4.rights.test_packet import example
from harness.r4.rights.packet import reconcile
packet, context = example("R07-FBX", "FX02")
print(reconcile(packet, **context))  # REVIEW_ONLY
PY
```

Supply a bounded, predecoded dictionary with unique keys. The example manufactures both sides for testing alone. For controlled reconciliation keep the following sources separate.

* Operator supplies a [fixture](../../../docs/stage-0/fixture.schema.json) plus environment as shown in the example. Use the register application label and exact build. Record the output as primary and the authoring source, intermediate files and dependencies as companions. List every exporter and converter in order. Keep settings, editions, identity mappings, losses and custody in the referenced immutable records.
* QA supplies the independently frozen expected packet and current OS, station, profile and importer inventory. Reconcile active builds against that packet before use. A changed build, pathway or setting needs fresh review. The custodian supplies observed file IDs mapped to measured (byte count, SHA-256) tuples from the sealed inventory.
* Licensing and fixture custodians supply current grants separately for authoring, each zero-based conversion step, import and every file ID. Each binds the entire reviewed packet via binding(expected), a Python JSON digest for matching only. Check authenticated scope, operator, location, retention, deletion and revocation externally before supplying grants. Use synthetic-local-replay only. Supply the trusted UTC day. Start dates are inclusive. Review and expiry dates are exclusive.
* Any error blocks reconciliation. REVIEW_ONLY means metadata matches the supplied records. Check the [private evidence protocol](../../../docs/stage-0/run-record.md) separately. A stale grant feed, false statement or compromised custodian cannot be detected from dictionary equality.
