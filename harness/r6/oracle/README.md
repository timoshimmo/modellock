# Programme A · paired design specification v1

**Metadata and synthetic controls only.** The four [catalogue requests](../../../docs/stage-0/fixture-catalogue.csv) FX01-R01-IFC, FX01-R01-FBX, FX02-R01-IFC and FX02-R01-FBX remain NOT_RUN. No Revit project, vendor content or customer model was used. This proposed authoring target supports E01, E03, E04 and E06 under the [corpus plan](../../../docs/stage-0/corpus.md) and SCN-FR-001, SCN-FR-002 and GEO-FR-004. Administrator, operator, fixture rights and independent review remain outstanding.

## Geometry target for the operator

Use the two [design inventories](evidence.json) as specifications after authorization. Both use right-handed millimetres, X east, Y north and Z up, with origin at the outside southwest deck corner on its top surface. Avoid true-north rotation and survey offsets in these controls. Record any differences in the actual source separately.

1. Set levels L00 and L01 at 0 and 3200. Create the deck from −200 to 0 and lid from 3200 to 3400, each spanning 6000 × 4100. Use 200 thick walls inside the footprint. North and south span full width. East and west span Y 200–3900. South has a full-depth clear opening from X 950 to 2000 and Z 0 to 2200. Model the sides and lintel as distinct solids. Freeze joins and record unintended splits or merges.
2. Create a nested bench assembly with a 900 × 500 × 450 seat and 100 × 500 × 250 arm above its left end. Place the first lower corner at (1200, 2500, 0), then mirror across X 2850. The second seat starts at X 3600 and its arm at X 4400. Target two occurrences, four children and eight shell solids. Preserve logical keys, parent relations, shared symbols, source element IDs, transforms, determinant signs and original winding in the private oracle. Child mirror flags in the recipe are local. The second assembly contributes the reflection.
3. FX01 intentionally has no authored material or saved presentation camera. If a route needs an export view or default materials, identify these as route additions. Keep the operator's independent source measurements separate from this design.

## FX02 additions

Use the same geometry. Apply the supplied slot map to every solid, using sRGB base swatches, linear roughness and metallic controls. The rear wall's interior face overrides the plaster base colour with one upright UV chart spanning its whole extent, U east and V up. Target an embedded colour chart and a relative linked roughness texture on the oak. Both original 8 × 8 BMP payloads are specified by [bitmap](controls.py), with exact byte counts and SHA-256 in the inventory. If authorized to materialize them, use a fresh restricted directory and record custody separately.

```sh
python -B - <<'PY'
from pathlib import Path
from tempfile import mkdtemp
from harness.r6.oracle.controls import bitmap
folder = Path(mkdtemp())
for key in ("chart", "roughness"):
    (folder / (key + ".bmp")).write_bytes(bitmap(key))
print(folder)
PY
```

Use a point luminaire at (3000, 2200, 2800), 800 lm and 3500 K. Save Primary at (3000, 650, 1500), aimed at (3000, 3100, 1500), +Z up. Target 14 mm focal length on a 36 × 24 mm gate, zero shift and 100–10000 mm clip distances. Both bench bounds fit the target frustum. Capture the actual crop, projection, light units and asset packaging. Treat absent camera support, unsupported channels, hidden defaults and conversions as unresolved differences. No assumed route support, silent substitution or approval to bind a camera.

## Rehearsal and later comparison

```sh
python -B harness/r6/oracle/controls.py | cmp - harness/r6/oracle/evidence.json
python -B -m unittest discover -s harness/r6/oracle -q
```

The generator exercises both families with three point units and two right-handed bases. A foot equals 1524/5 mm. Y-up stores (X, Z, −Y). Rational strings avoid rounding. Labelled lens, sensor and clip values remain in mm. Ten challenge cases change measured fields and four withhold evidence. EXACT_CONTROL means equality of a synthetic subset, including deliberately empty FX01 camera and appearance inventories. No tolerance, import capability, independent witness or production assurance is implied.

For each family, freeze one source revision before both exports. Independent QA must measure landmarks, occurrence identities, axis and unit conversions, camera and asset facts before inspecting results. Seal source and dependency hashes, use separate export instance IDs and compare each output against those measurements, then compare the two loss reports. Keep lineage siblings in one partition. The local checker compares boxes and labelled metadata only. It cannot establish topology, arbitrary transforms, occlusion, export eligibility or visual fidelity. Actual files require separately authorized intake and reviewed isolation.
