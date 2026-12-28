# E09 row 09 · R2 synthetic calibration

**FAIL for qualification.** GEO-FR-005/010/011/012, GEO-QA-102/103, AUD-C-01. R1 correctly detects exact stored differences. Those differences alone cannot establish author intent after numerical re-evaluation.

An AI QA reviewer outside the R1 comparator implementation designed three new integer-millimetre models after seeing its code. Each contains a pair of instanced plates on a rack and a perspective camera. The triangular gusset, concave step and chamfered plate use distinct offsets, thicknesses and outlines. Labels follow the input recipe before evaluation. This targeted stress set deliberately exercises non-binary decimals. It cannot estimate incidence in customer scenes.

[Generator](calibrate.py) seals fresh synthetic Lab 07 records without reading prior scenes. Mock tool metadata selects each frozen IFC4 and FBX7400 profile path. Source hashes identify the design recipes. Neither toolchain ran. There is no file, import, real route, render, independent custody or human approval credit. SHA-256 checks pin both comparison implementations from R1. Nothing was tuned.

## [Measured results](evidence.json)

Each profile path gave the same counts below. Three designs × seven candidate recipes × two selectors gave 42 comparisons, 60 scored dimensions. The same three unchanged candidates score both geometry and camera. The other four recipes each score one dimension. The two selector runs repeat designs and are correlated.

| Per selector | Lab 08 | R1 |
|---|---|---|
| Geometry · 9 unchanged | 9 TN | 3 TN, 6 FP |
| Geometry · 6 intentional edits | 3 TP, 3 FN | 6 TP |
| Camera · 9 unchanged | 6 TN, 3 FP | 6 TN, 3 FP |
| Camera · 3 intentional edits | 3 TP | 3 TP |
| Geometry · 3 withheld faces | 3 BLOCKED | 3 BLOCKED |

Positive means a deliberate edit. Unchanged means the same integer design re-evaluated by division by 1000, multiplication by 0.001 or division by 10 then 100. Exact repeats stayed SAME. Both alternative evaluations raised R1 geometry alerts with peak input error 4.44 × 10⁻¹⁶ m. Only multiplication raised camera alerts. The baseline near plane of 43 mm multiplied by 0.001 yields exactly the next binary64 value above 43 / 1000, also produced by the intentional near-plane edit. Both differ by 6.94 × 10⁻¹⁸ m. The optical field alone cannot separate them.

Lab 08 missed each one-step thickness increase. Both versions caught a 1 mm instance slide. The recorded maximum covers input coordinates, local/world translations or the tested camera near plane in metres. It does not measure topology or rendered deviation. Every delivery stayed BLOCKED.

## Replay

Use the [Lab 08 environment](../../code_review/prompt-08.md) from the repository root.

```sh
python -B -m unittest discover -s harness/r2/calibration
python -B -m harness.r2.calibration.calibrate
```

Four tests pin replay, coverage, adverse counts and the optical ambiguity. Passing these checks preserves the observed failures. Geometry, QA and Product still need an agreed equality definition and error budget per route, independent real re-evaluation and blinded edits with recorded provenance. Preserve the immutable reference and withhold uncertain outputs until then.
